# kinsoku

[![tests](https://github.com/solomonriaz/kinsoku/actions/workflows/tests.yml/badge.svg)](https://github.com/solomonriaz/kinsoku/actions/workflows/tests.yml)

Breaks paragraphs that mix Chinese and English into lines. It follows the Chinese punctuation rules and looks at the whole paragraph, so that no single line is stretched far more than the others. In 145 test paragraphs, very loose lines dropped from 17 to 5 compared with filling line by line.

![The same paragraph set greedily and optimally](example.svg)

The darker a line, the more it had to be stretched. This is the test paragraph with the largest difference.

```python
from kinsoku import optimal, pieces

for line in optimal(pieces("我用 Python 写了一个小小的 web server，速度很快。"), width=12):
    print(line.text)
```

## Inspired by Alibaba Cloud and the Qwen team

[Qwen](https://github.com/QwenLM/Qwen3) models read and write many languages, and an answer about code in Chinese is full of English words. Text like that is harder to lay out than either language alone. I wanted to help with the last step, where the answer becomes a page.

This is an independent project. It is not affiliated with Alibaba or the Qwen team, and it does not use a language model.

## How it works

1. **Where a line may end.** Chinese can break after almost any character. A comma, a period or a closing bracket may not start a line, and an opening bracket may not end one. These rules are called 禁则 in Chinese and kinsoku in Japanese, and the W3C describes them in its [requirements for Chinese text layout](https://www.w3.org/TR/clreq/). English breaks at spaces only.
2. **Small gaps.** Chinese and English get a quarter of a character between them, whether or not someone typed a space. Punctuation can give up its empty half at the end of a line.
3. **The best set of breaks.** Every line gets a cost that grows quickly with the stretch it needs, as in the method by Knuth and Plass (1981). Dynamic programming finds the breaks with the lowest total.

A curly quote looks the same in both languages and needs a different width in each. It follows the text in front of it.

## Results

From `results.json`, written by `python benchmark.py`. Five paragraphs at 29 widths each.

| | Line by line | Whole paragraph |
|---|---|---|
| Very loose lines, of 914 | 17 | 5 |
| Stretch of the worst line, on average | 0.43 | 0.30 |
| Lines in total | 914 | 914 |

In 79 of the 145 cases both ways give the same result. Speed is about 110,000 characters per second.

A test compares the result with all possible sets of up to five breaks on 60 short texts, and nothing better exists.

## Run it

```
git clone https://github.com/solomonriaz/kinsoku
cd kinsoku
pip install -e ".[dev]"
pytest
python benchmark.py
```

## Limitations

- English widths are a rough estimate. Pass your own `measure` function to use real font widths.
- English words are never hyphenated, so narrow columns with long words stay loose.
- Horizontal text only, and simplified Chinese punctuation was tested the most.
- `line.text` leaves out the small gaps between the scripts. They are in `line.pieces`, for whatever draws the page.
- I wrote the five test paragraphs myself.

## License

MIT, for the code in this repository.
