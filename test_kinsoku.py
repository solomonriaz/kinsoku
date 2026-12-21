import math
import random
from functools import cache
from itertools import combinations, pairwise

import pytest

from kinsoku import NOT_FIRST, NOT_LAST, _line, greedy, optimal, pieces, svg
from samples import SAMPLES


def joined(lines):
    return "".join("".join(p.text for p in line.pieces) for line in lines)


@pytest.mark.parametrize("breaker", [greedy, optimal])
@pytest.mark.parametrize("text", SAMPLES)
@pytest.mark.parametrize("width", range(12, 40))
def test_nothing_is_lost_and_no_rule_is_broken(breaker, text, width):
    lines = breaker(pieces(text), width)
    assert joined(lines) == "".join(text.split())
    for line in lines:
        assert line.slack >= -1e-6
    for before, after in pairwise(lines):
        assert before.pieces[-1].text[-1] not in NOT_LAST
        assert after.pieces[0].text[0] not in NOT_FIRST


def total(lines):
    return sum(line.cost for line in lines)


@pytest.mark.parametrize("seed", range(60))
def test_no_other_way_to_break_is_better(seed):
    """Tries every set of breaks on short texts."""
    rng = random.Random(seed)
    text = rng.choice(SAMPLES)
    at = rng.randrange(len(text) - 40)
    parts, width = pieces(text[at : at + 24]), rng.randint(6, 10)
    allowed = [i + 1 for i, p in enumerate(parts[:-1]) if p.breaks]

    @cache
    def cost(a, b):
        return _line(parts, a, b, width).cost

    best = min(
        sum(cost(a, b) for a, b in pairwise([0, *cuts, len(parts)]))
        for count in range(min(6, len(allowed) + 1))
        for cuts in combinations(allowed, count)
    )
    found = total(optimal(parts, width))
    assert found == pytest.approx(best) or (math.isinf(best) and math.isinf(found))


def test_never_worse_than_greedy():
    for text in SAMPLES:
        for width in range(10, 45):
            parts = pieces(text)
            assert total(optimal(parts, width)) <= total(greedy(parts, width)) + 1e-9


def test_pieces():
    found = pieces("用 Python 写“程序”，很快……好")
    assert [p.text for p in found] == list("用") + ["Python"] + list("写“程序”，很快……好")
    assert [p.text for p in found if not p.breaks] == ["“", "序", "”", "快", "…"]
    # The seam between the scripts gets the same small gap, typed or not. A comma has its own.
    assert pieces("文E")[0].space == pieces("文 E")[0].space > 0
    assert pieces("，E")[0].space == 0


def test_quotes_follow_the_script_around_them():
    english = pieces("The word “no” isn’t here")
    assert [p.text for p in english] == ["The", "word", "“no”", "isn’t", "here"]
    chinese = pieces("我说：“ok”。")
    assert [p.width for p in chinese if p.text in "“”"] == [1, 1]
    assert [p.text for p in pieces("“你好”")] == list("“你好”")


def test_a_word_wider_than_the_line():
    lines = optimal(pieces("一个 incomprehensibilities 词"), 5)
    assert joined(lines) == "一个incomprehensibilities词"


def test_a_comma_can_give_up_its_empty_half():
    (first, _) = optimal(pieces("一二三四，五六"), 4.5)
    assert first.text == "一二三四，"


def test_svg_is_well_formed():
    from xml.etree import ElementTree

    parts = pieces(SAMPLES[2] + " a < b & c")
    ElementTree.fromstring(svg({"greedy": greedy(parts, 20), "optimal": optimal(parts, 20)}, 20))
