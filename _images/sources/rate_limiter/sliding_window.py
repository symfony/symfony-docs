# /// script
# requires-python = ">=3.11"
# dependencies = ["uharfbuzz==0.57.0"]
# ///
"""A window of 1 hour that slides over time and accepts 5 requests (rate_limiter.rst).

Run: uv run _images/sources/rate_limiter/sliding_window.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(next(p for p in Path(__file__).resolve().parents if (p / 'toolkit.py').exists())))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from toolkit import *  # noqa: E402,F403
from _timeline import *  # noqa: E402,F403

LIMIT = 5                      # requests accepted in any period of 1 hour
SHOWN = 7                      # the window is drawn when it ends in this column (11:45)

# a request is accepted if fewer than LIMIT requests were accepted in the last hour
columns = []
for i, hits in enumerate(HITS):
    recent = sum(accepted for accepted, rejected in columns[max(0, i - WINDOW + 1):i])
    accepted = min(hits, LIMIT - recent)
    columns.append((accepted, hits - accepted))

draw_legend(LEGEND)

# the window, with an arrow that shows the direction in which it slides
right, cy = draw_window(SHOWN - WINDOW + 1)
arrow((right + 8, cy), (right + 40, cy))

for i, (accepted, rejected) in enumerate(columns):
    draw_column(i, [BLUE] * accepted + [ROSE] * rejected, BOTTOM, AXIS_Y)
draw_axis(AXIS_Y)

save(
    HEIGHT,
    'A sliding window rate limiter over time',
    'The same timeline and requests as in the fixed window example, with a window of 1 hour that slides '
    'over time. The window that ends at 11:45 already contains 5 accepted requests, so the sixth one is '
    'rejected.',
)
