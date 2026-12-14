# /// script
# requires-python = ">=3.11"
# dependencies = ["uharfbuzz==0.57.0"]
# ///
"""Fixed windows of 1 hour that accept 5 requests each (rate_limiter.rst).

Run: uv run _images/sources/rate_limiter/fixed_window.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(next(p for p in Path(__file__).resolve().parents if (p / 'toolkit.py').exists())))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from toolkit import *  # noqa: E402,F403
from _timeline import *  # noqa: E402,F403

LIMIT = 5                      # requests accepted in each window

# a window starts with the first request received when no other window is open
windows, columns, start, count = [], [], None, 0
for i, hits in enumerate(HITS):
    if start is not None and i >= start + WINDOW:
        start = None
    if hits and start is None:
        start, count = i, 0
        windows.append(i)
    accepted = min(hits, LIMIT - count)
    count += accepted
    columns.append((accepted, hits - accepted))

draw_legend(LEGEND)
for first in windows:
    draw_window(first)
for i, (accepted, rejected) in enumerate(columns):
    draw_column(i, [BLUE] * accepted + [ROSE] * rejected, BOTTOM, AXIS_Y)
draw_axis(AXIS_Y)

save(
    HEIGHT,
    'A fixed window rate limiter over time',
    'A timeline from 10:00 to 13:30 with three windows of 1 hour that start at 10:15, 11:30 and 12:30, when '
    'the first request of each window arrives. Each window accepts 5 requests and rejects the rest: the '
    'sixth request of the first two windows is rejected.',
)
