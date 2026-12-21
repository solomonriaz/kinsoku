"""Greedy against optimal on five paragraphs and many widths. Writes results.json and example.svg."""

import json
import time
from itertools import product
from pathlib import Path
from statistics import mean

from kinsoku import greedy, optimal, pieces, svg
from samples import SAMPLES


def openness(lines):
    """Extra space per seam, in em, for every line that has to be stretched."""
    found = []
    for line in lines[:-1]:
        stretch = sum(p.stretch for p in line.pieces[:-1])
        found.append(max(0.0, line.slack) / stretch if stretch else 9.0)
    return found


if __name__ == "__main__":
    totals = {"greedy": [], "optimal": []}
    lines, worst, better, same = {"greedy": 0, "optimal": 0}, {"greedy": [], "optimal": []}, 0, 0
    cases = list(product(SAMPLES, range(12, 41)))
    for text, width in cases:
        parts = pieces(text)
        made = {"greedy": greedy(parts, width), "optimal": optimal(parts, width)}
        for name, result in made.items():
            totals[name] += openness(result)
            worst[name].append(max(openness(result)))
            lines[name] += len(result)
        better += worst["optimal"][-1] < worst["greedy"][-1] - 1e-9
        same += [x.text for x in made["greedy"]] == [x.text for x in made["optimal"]]
    long = pieces("".join(SAMPLES) * 10)
    begin = time.perf_counter()
    optimal(long, 30)
    seconds = time.perf_counter() - begin
    results = {
        "paragraphs": len(cases),
        "same_result": same,
        "worst_line_better": better,
        "very_loose_lines": {n: sum(x > 1 for x in t) for n, t in totals.items()},
        "worst_line_on_average": {n: round(mean(w), 3) for n, w in worst.items()},
        "lines": lines,
        "characters_per_s": round(sum(len(p.text) for p in long) / seconds),
    }
    print(json.dumps(results, indent=2))
    Path("results.json").write_text(json.dumps(results, indent=2))
    gains = [g - o for g, o in zip(worst["greedy"], worst["optimal"])]
    text, width = cases[gains.index(max(gains))]  # the picture shows the largest difference
    parts = pieces(text)
    Path("example.svg").write_text(
        svg({"greedy": greedy(parts, width), "optimal": optimal(parts, width)}, width)
    )
