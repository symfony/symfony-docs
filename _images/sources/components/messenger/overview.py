# /// script
# requires-python = ">=3.11"
# dependencies = ["uharfbuzz==0.57.0"]
# ///
"""How the main concepts of Messenger relate to each other (messenger.rst).

Run: uv run _images/sources/components/messenger/overview.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(next(p for p in Path(__file__).resolve().parents if (p / 'toolkit.py').exists())))
from toolkit import *  # noqa: E402,F403

# --- content ------------------------------------------------------------------
YOURS, MESSENGER, EXTERNAL = EMERALD, BLUE, NEUTRAL
APPLICATION, HANDLER = 'Application', 'Handler'
BUS, SENDER, RECEIVER = 'Bus', 'Sender', 'Receiver'
BROKER = 'Message broker'
MESSAGE, ENVELOPE = 'message', 'envelope'  # what travels on each arrow

# --- layout ---------------------------------------------------------------------
BOX_H, ROW_GAP = 44, 34
TOP = MARGIN
BOTTOM_ROW = TOP + BOX_H + ROW_GAP
HEIGHT = BOTTOM_ROW + BOX_H + MARGIN
YOURS_X, YOURS_W = MARGIN, 150
BUS_X, BUS_W = 230, 120
TRANSPORT_X, TRANSPORT_W = 426, 130      # the sender and the receiver
BROKER_X, BROKER_W = WIDTH - MARGIN - 150, 150
GAP = 6                                  # distance between an arrow and the box it touches


def box(x, y, width, height, label, hue):
    cell(x, y, width, height, hue)
    text(x + width / 2, baseline(y + height / 2, 14), label, 'sans-medium', 14, anchor='middle')


def link(x1, x2, cy, label=None):
    arrow((x1, cy), (x2, cy))
    if label:
        text((x1 + x2) / 2, cy - 8, label, 'sans', 12, MUTED, 'middle')


# the bus and the broker take part in both directions
box(BUS_X, TOP, BUS_W, HEIGHT - 2 * MARGIN, BUS, MESSENGER)
box(BROKER_X, TOP, BROKER_W, HEIGHT - 2 * MARGIN, BROKER, EXTERNAL)

# dispatching: application -> bus -> sender -> broker
cy = TOP + BOX_H / 2
box(YOURS_X, TOP, YOURS_W, BOX_H, APPLICATION, YOURS)
box(TRANSPORT_X, TOP, TRANSPORT_W, BOX_H, SENDER, MESSENGER)
link(YOURS_X + YOURS_W + GAP, BUS_X - GAP, cy, MESSAGE)
link(BUS_X + BUS_W + GAP, TRANSPORT_X - GAP, cy, ENVELOPE)
link(TRANSPORT_X + TRANSPORT_W + GAP, BROKER_X - GAP, cy)

# consuming: broker -> receiver -> bus -> handler
cy = BOTTOM_ROW + BOX_H / 2
box(YOURS_X, BOTTOM_ROW, YOURS_W, BOX_H, HANDLER, YOURS)
box(TRANSPORT_X, BOTTOM_ROW, TRANSPORT_W, BOX_H, RECEIVER, MESSENGER)
link(BROKER_X - GAP, TRANSPORT_X + TRANSPORT_W + GAP, cy)
link(TRANSPORT_X - GAP, BUS_X + BUS_W + GAP, cy, ENVELOPE)
link(BUS_X - GAP, YOURS_X + YOURS_W + GAP, cy, MESSAGE)

save(
    HEIGHT,
    'The main concepts of Messenger',
    'The application dispatches a message to the bus, which wraps it in an envelope and passes it to a '
    'sender, which sends it to a message broker. In the opposite direction, a receiver gets the envelope '
    'from the message broker and passes it to the bus, which calls the handler of the message.',
)
