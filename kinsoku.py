"""Optimal line breaking for text that mixes Chinese and English.

Chinese can break after almost any character, but some punctuation may not start a line and some
may not end one (jinze in Chinese, kinsoku in Japanese). English breaks only at spaces. Lines should
come out evenly full. Breaking greedily, as browsers do, gets the rules right and the evenness wrong,
because it never looks ahead. Knuth and Plass (1981) look at the whole paragraph instead.

Widths are in em, the width of one Chinese character.
"""

from __future__ import annotations

import math
import unicodedata
from collections.abc import Callable
from dataclasses import dataclass

NOT_FIRST = frozenset("，。、；：？！）》」』】〉”’…—·～％,.;:?!)]}%")
NOT_LAST = frozenset("（《「『【〈“‘([{￥$#")
HALF = frozenset("，。、；：）》」』】〉（《「『【〈")  # half of these is empty space
GAP = 0.25  # between Chinese and English, where the text has no space


@dataclass(frozen=True)
class Piece:
    """Text that stays together."""

    text: str
    width: float
    space: float = 0.0  # after it, gone at the end of a line
    stretch: float = 0.0  # how easily that space, or the seam after it, opens up
    trim: float = 0.0  # empty half of a punctuation mark that can go at the end of a line
    breaks: bool = True  # may a line end here?


def latin_width(text: str) -> float:
    """A rough stand-in for a proportional font."""
    narrow, wide = "ijltfrI.,;:'!|()[]", "mwMW@%"
    return sum(0.28 if c in narrow else 0.83 if c in wide else 0.67 if c.isupper() else 0.52 for c in text)  # fmt: skip


def is_wide(char: str) -> bool:
    return unicodedata.east_asian_width(char) in "WF" or char in "“”‘’…—·"


def _wide(text: str) -> list[bool]:
    """Which characters take a full Chinese width. A curly quote looks the same in both scripts, so
    it follows the character before it, and a closing one follows its opening one."""
    found: list[bool] = []
    opened: list[bool] = []
    for i, char in enumerate(text):
        wide = is_wide(char)
        if char in "“”‘’":
            before = text[:i].rstrip()
            wide = found[len(before) - 1] if before else is_wide(text[i + 1 : i + 2] or "一")
            if char in "“‘":
                opened.append(wide)
            elif opened and not (char == "’" and text[i + 1 : i + 2].isalpha()):
                wide = opened.pop()
        found.append(wide)
    return found


def pieces(text: str, measure: Callable[[str], float] = latin_width) -> list[Piece]:
    """Cuts a paragraph at every place where a line may end."""
    text = " ".join(text.split())
    tokens: list[tuple[str, bool, bool]] = []  # (text, is Chinese, followed by a space)
    for char, wide in zip(text, _wide(text)):
        if char == " ":
            tokens[-1] = (*tokens[-1][:2], True)
        elif tokens and not (wide or tokens[-1][1] or tokens[-1][2]):
            tokens[-1] = (tokens[-1][0] + char, False, False)  # inside an English word
        else:
            tokens.append((char, wide, False))

    found = []
    for i, (token, wide, spaced) in enumerate(tokens):
        after, after_wide = tokens[i + 1][:2] if i + 1 < len(tokens) else ("", wide)
        breaks = bool(after) and after[0] not in NOT_FIRST and token[-1] not in NOT_LAST
        if token[0] in "…—" and after[:1] == token[0]:
            breaks = False  # …… and —— are two characters and one mark
        mixed = wide != after_wide
        punctuation = token[-1] in NOT_FIRST | NOT_LAST or after[:1] in NOT_FIRST | NOT_LAST
        space = 0.0
        if spaced:
            space = GAP if wide or mixed else 0.28
        elif mixed and not (punctuation and (wide and token in HALF or after[:1] in HALF)):
            space = GAP
        found.append(
            Piece(
                token,
                1.0 if wide else measure(token),
                space if after else 0.0,
                (1.0 if space else 0.25) if after and breaks or space else 0.0,
                0.5 if token in HALF and token not in NOT_LAST else 0.0,
                breaks or not after,
            )
        )
    return found


@dataclass(frozen=True)
class Line:
    pieces: tuple[Piece, ...]
    natural: float  # width before the spaces are opened up or squeezed
    slack: float  # what is missing to a full line, negative if it is too full
    last: bool

    @property
    def text(self) -> str:
        made = "".join(p.text + (" " if p.space and p.space != GAP else "") for p in self.pieces)
        return made.rstrip()

    @property
    def cost(self) -> float:
        """Knuth and Plass's demerits, on the slack relative to what the line can absorb."""
        return _cost(self.slack, sum(p.stretch for p in self.pieces[:-1]), self.last)


def _cost(slack: float, stretch: float, last: bool) -> float:
    if slack < -1e-9:
        return math.inf  # nothing here can shrink
    if last or slack < 1e-9:
        return 1.0
    ratio = slack / stretch if stretch else slack * 10
    return (1 + 10 * ratio**3) ** 2


def _line(parts: list[Piece], start: int, end: int, width: float) -> Line:
    inside = parts[start:end]
    natural = sum(p.width + p.space for p in inside) - inside[-1].space
    if natural > width:
        natural -= min(inside[-1].trim, natural - width)
    return Line(tuple(inside), natural, width - natural, end == len(parts))


def greedy(parts: list[Piece], width: float) -> list[Line]:
    """Fills every line as far as it goes, then moves on."""
    lines, start = [], 0
    while start < len(parts):
        best, end = None, start
        while end < len(parts):
            end += 1
            line = _line(parts, start, end, width)
            if parts[end - 1].breaks:
                if best is not None and line.slack < -1e-9:
                    break
                best = end
                if line.slack < -1e-9:
                    break  # a single piece wider than the line has to stick out
            elif line.slack < -1 and best is not None:
                break
        assert best is not None
        lines.append(_line(parts, start, best, width))
        start = best
    return lines


def optimal(parts: list[Piece], width: float) -> list[Line]:
    """The breaks with the lowest total cost, by dynamic programming over all of them."""
    best: list[tuple[float, int]] = [(0.0, 0)] + [(math.inf, -1)] * len(parts)
    sums, stretches = [0.0], [0.0]
    for p in parts:
        sums.append(sums[-1] + p.width + p.space)
        stretches.append(stretches[-1] + p.stretch)
    first = 0
    for end in range(1, len(parts) + 1):
        final = parts[end - 1]
        if not final.breaks:
            continue
        while sums[end] - sums[first] - final.space - final.trim > width + 1e-9 and first < end - 1:
            first += 1
        for start in range(first, end):
            if best[start][1] < 0:
                continue
            natural = sums[end] - sums[start] - final.space
            if natural > width:
                natural -= min(final.trim, natural - width)
            stretch = stretches[end - 1] - stretches[start]
            cost = best[start][0] + _cost(width - natural, stretch, end == len(parts))
            if cost < best[end][0]:
                best[end] = (cost, start)
    if best[-1][1] < 0:
        return greedy(parts, width)  # something is wider than a line, so nothing fits perfectly
    cuts, end = [], len(parts)
    while end:
        cuts.append((best[end][1], end))
        end = best[end][1]
    return [_line(parts, start, end, width) for start, end in reversed(cuts)]


def svg(columns: dict[str, list[Line]], width: float, size: int = 18) -> str:
    """The same paragraph set in several ways, next to each other, justified."""
    gap, top = 3.0, 2.6
    rows = max(len(lines) for lines in columns.values())
    total = len(columns) * (width + gap) - gap + 2
    box = f"0 0 {total * size:.0f} {(top + rows * 1.7 + 0.6) * size:.0f}"
    font = "'Songti SC','Noto Serif CJK SC',Georgia,serif"
    out = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{box}" font-size="{size}" font-family="{font}">',
        '<rect width="100%" height="100%" fill="#fbfaf7"/>',
    ]  # fmt: skip
    for number, (title, lines) in enumerate(columns.items()):
        left = 1 + number * (width + gap)
        out.append(
            f'<text x="{left * size:.1f}" y="{1.4 * size:.1f}" fill="#8a8578">{title}</text>'
        )
        for row, line in enumerate(lines):
            stretch = sum(p.stretch for p in line.pieces[:-1])
            ratio = 0.0 if line.last or not stretch else max(0.0, line.slack) / stretch
            x, y = left, top + row * 1.7 + 0.8
            loose = min(1.0, ratio / 1.2)
            out.append(
                f'<rect x="{left * size:.1f}" y="{(y - 1.1) * size:.1f}" width="{width * size:.1f}" '
                f'height="{1.6 * size:.1f}" fill="#d9622b" opacity="{0.35 * loose:.2f}"/>'
            )
            for p in line.pieces:
                shown = p.text.replace("&", "&amp;").replace("<", "&lt;")
                fixed = (
                    f' textLength="{p.width * size:.1f}" lengthAdjust="spacingAndGlyphs"'
                    if len(p.text) > 1
                    else ""
                )
                out.append(f'<text x="{x * size:.1f}" y="{y * size:.1f}" fill="#222"{fixed}>{shown}</text>')  # fmt: skip
                x += p.width + p.space + p.stretch * ratio
    return "\n".join([*out, "</svg>"])
