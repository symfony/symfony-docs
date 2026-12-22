# /// script
# requires-python = ">=3.11"
# dependencies = ["uharfbuzz==0.57.0"]
# ///
"""How a client discovers the URL of the Mercure hub (mercure.rst).

Run: uv run _images/sources/mercure/discovery.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(next(p for p in Path(__file__).resolve().parents if (p / 'toolkit.py').exists())))
from toolkit import *  # noqa: E402,F403

# --- content ------------------------------------------------------------------
CLIENT, APPLICATION, HUB = 'Client', 'Symfony application', 'Mercure hub'
REQUEST = 'GET /books/1'
RESPONSE = 'Link: <https://hub.example.com/.well-known/mercure>; rel="mercure"'
SUBSCRIBE = 'Subscribe'

# --- layout ---------------------------------------------------------------------
CLIENT_W, SERVER_W = 110, 160
SERVER_X = WIDTH - MARGIN - SERVER_W
BOX_H = 72                               # the client and the application exchange two messages
HUB_H, ROW_GAP = 44, 30
TOP = MARGIN + 16                        # room for the label of the request
HUB_Y = TOP + BOX_H + ROW_GAP
HEIGHT = HUB_Y + HUB_H + MARGIN
GAP = 6                                  # distance between an arrow and the box it touches
CODE = 12


def box(x, y, width, height, label, hue):
    cell(x, y, width, height, hue)
    text(x + width / 2, baseline(y + height / 2, 14), label, 'sans-medium', 14, anchor='middle')


box(MARGIN, TOP, CLIENT_W, BOX_H, CLIENT, NEUTRAL)
box(SERVER_X, TOP, SERVER_W, BOX_H, APPLICATION, BLUE)
box(SERVER_X, HUB_Y, SERVER_W, HUB_H, HUB, AMBER)
left, right, middle = MARGIN + CLIENT_W + GAP, SERVER_X - GAP, (MARGIN + CLIENT_W + SERVER_X) / 2

# 1. the client requests a resource
request_y = TOP + 18
arrow((left, request_y), (right, request_y))
step(left + 10, request_y, 1)
text(middle, request_y - 9, REQUEST, 'mono', CODE, anchor='middle')

# 2. the response includes a header with the URL of the hub
response_y = TOP + BOX_H - 18
arrow((right, response_y), (left, response_y))
step(right - 10, response_y, 2)
width = text(middle, response_y + 20, RESPONSE, 'mono', CODE, anchor='middle')
assert width <= right - left - 16, 'the Link header does not fit between the boxes'

# 3. the client subscribes to the updates of the hub
hub_cy, client_cx = HUB_Y + HUB_H / 2, MARGIN + CLIENT_W / 2
arrow((client_cx, TOP + BOX_H + GAP), (client_cx, hub_cy), (right, hub_cy))
step(client_cx, TOP + BOX_H + GAP + 10, 3)
text(middle, hub_cy - 9, SUBSCRIBE, 'sans', 12, MUTED, 'middle')

save(
    HEIGHT,
    'The discovery mechanism of Mercure',
    'A client requests the /books/1 resource to the Symfony application. The response includes a Link '
    'header with the URL of the Mercure hub, which the client uses to subscribe to the updates of the hub.',
)
