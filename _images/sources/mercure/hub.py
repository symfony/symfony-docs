# /// script
# requires-python = ">=3.11"
# dependencies = ["uharfbuzz==0.57.0"]
# ///
"""The Symfony application publishes updates to the Mercure hub, which sends them to the clients (mercure.rst).

Run: uv run _images/sources/mercure/hub.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(next(p for p in Path(__file__).resolve().parents if (p / 'toolkit.py').exists())))
from toolkit import *  # noqa: E402,F403

# --- content ------------------------------------------------------------------
APPLICATION, HUB = 'Symfony application', 'Mercure hub'
CLIENTS = ['Web browsers', 'Mobile apps', 'IoT devices']
PUBLISH, BROADCAST = 'POST', 'SSE'       # how the updates travel

# --- layout ---------------------------------------------------------------------
BOX_H, ROW = 44, 58                      # height of the boxes and distance between rows
APP_X, APP_W = MARGIN, 180
HUB_X, HUB_W = 300, 150
CLIENT_W = 170
CLIENT_X = WIDTH - MARGIN - CLIENT_W
GAP = 6                                  # distance between an arrow and the box it touches
HEIGHT = MARGIN + (len(CLIENTS) - 1) * ROW + BOX_H + MARGIN
MIDDLE = HEIGHT / 2


def box(x, cy, width, label, hue):
    cell(x, cy - BOX_H / 2, width, BOX_H, hue)
    text(x + width / 2, baseline(cy, 14), label, 'sans-medium', 14, anchor='middle')


box(APP_X, MIDDLE, APP_W, APPLICATION, BLUE)
box(HUB_X, MIDDLE, HUB_W, HUB, AMBER)
arrow((APP_X + APP_W + GAP, MIDDLE), (HUB_X - GAP, MIDDLE))
text((APP_X + APP_W + HUB_X) / 2, MIDDLE - 8, PUBLISH, 'mono', 12, MUTED, 'middle')

# the hub broadcasts each update to all the connected clients
split_x = (HUB_X + HUB_W + CLIENT_X) / 2 + 20
text((HUB_X + HUB_W + split_x) / 2, MIDDLE - 8, BROADCAST, 'mono', 12, MUTED, 'middle')
for i, client in enumerate(CLIENTS):
    cy = MARGIN + i * ROW + BOX_H / 2
    box(CLIENT_X, cy, CLIENT_W, client, NEUTRAL)
    if cy == MIDDLE:
        arrow((HUB_X + HUB_W + GAP, cy), (CLIENT_X - GAP, cy))
    else:
        arrow((split_x, MIDDLE), (split_x, cy), (CLIENT_X - GAP, cy))

save(
    HEIGHT,
    'The role of the Mercure hub',
    'The Symfony application publishes updates to the Mercure hub with POST requests, and the hub sends '
    'them to all the connected clients (web browsers, mobile apps and IoT devices) using server-sent events.',
)
