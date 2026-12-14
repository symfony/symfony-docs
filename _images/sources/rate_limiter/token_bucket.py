# /// script
# requires-python = ">=3.11"
# dependencies = ["uharfbuzz==0.57.0"]
# ///
"""A token bucket of size 4 that gets 1 token every 15 minutes (rate_limiter.rst).

Run: uv run _images/sources/rate_limiter/token_bucket.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(next(p for p in Path(__file__).resolve().parents if (p / 'toolkit.py').exists())))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from toolkit import *  # noqa: E402,F403
from _timeline import *  # noqa: E402,F403

SIZE = 4                       # tokens that fit in the bucket; it starts full and gets a token in each column

# this image has no windows: the columns are as tall as the bucket
TOP = LEGEND_CY + 22
BOTTOM = TOP + SIZE * (CELL_H + CELL_GAP) - CELL_GAP
AXIS_Y = BOTTOM + 14
HEIGHT = AXIS_Y + 34 + MARGIN

draw_legend([(NEUTRAL, 'Unused token'), *LEGEND])

# one column per interval: the bucket gets a token and then the requests take tokens from it
tokens = SIZE
for i, hits in enumerate(HITS):
    if i > 0:
        tokens = min(SIZE, tokens + 1)
    accepted = min(hits, tokens)
    rejected = hits - accepted
    places = [BLUE] * accepted + [NEUTRAL] * (tokens - accepted) + [ROSE] * rejected + [None] * SIZE
    draw_column(i, places[:SIZE], BOTTOM, AXIS_Y)
    tokens -= accepted
draw_axis(AXIS_Y)

save(
    HEIGHT,
    'A token bucket rate limiter over time',
    'A timeline from 10:00 to 13:30 in intervals of 15 minutes showing a bucket that holds up to 4 tokens '
    'and gets 1 token per interval. Each accepted request takes a token; when the bucket is empty, as it '
    'happens at 11:45, the request is rejected. After 12:30 there are no more requests and the bucket '
    'fills up again.',
)
