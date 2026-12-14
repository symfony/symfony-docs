# /// script
# requires-python = ">=3.11"
# dependencies = ["uharfbuzz==0.57.0"]
# ///
"""The two-step process used to (de)serialize objects (serializer.rst).

Run: uv run _images/sources/serializer/serializer_workflow.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(next(p for p in Path(__file__).resolve().parents if (p / 'toolkit.py').exists())))
from toolkit import *  # noqa: E402,F403

# --- content ------------------------------------------------------------------
BOXES = [  # (label, hint, hue)
    ('Object', None, BLUE),
    ('Array', None, NEUTRAL),
    ('Format', 'JSON, XML, CSV, YAML', EMERALD),
]
STEPS = [('normalize()', 'denormalize()'), ('encode()', 'decode()')]  # (to the right, to the left)
WHOLE = ('serialize()', 'deserialize()')

# --- layout ---------------------------------------------------------------------
BOX_W, BOX_H = 170, 64
GAP = 135                  # room for the arrows between two boxes and their labels
LEFT = (WIDTH - len(BOXES) * BOX_W - (len(BOXES) - 1) * GAP) / 2
OUTER = 30                 # distance from the boxes to the serialize()/deserialize() arrows
LABEL = 22                 # room for the label of those arrows
TOP = MARGIN + LABEL + OUTER
BOTTOM = TOP + BOX_H
HEIGHT = BOTTOM + OUTER + LABEL + MARGIN
ARROW_GAP = 6              # distance between an arrow and the box it touches
CODE = 12.5                # size of the method names


def center_x(i):
    return LEFT + i * (BOX_W + GAP) + BOX_W / 2


for i, (label, hint, hue) in enumerate(BOXES):
    x = LEFT + i * (BOX_W + GAP)
    cell(x, TOP, BOX_W, BOX_H, hue)
    cy = TOP + BOX_H / 2
    if hint is None:
        text(center_x(i), baseline(cy, 15), label, 'sans-medium', 15, anchor='middle')
    else:
        text(center_x(i), cy - 3, label, 'sans-medium', 15, anchor='middle')
        text(center_x(i), cy + 15, hint, 'sans', 12, MUTED, 'middle')

# each step converts between two consecutive boxes, in both directions
for i, (forward, backward) in enumerate(STEPS):
    x1 = LEFT + i * (BOX_W + GAP) + BOX_W + ARROW_GAP
    x2 = x1 + GAP - 2 * ARROW_GAP
    middle = (x1 + x2) / 2
    arrow((x1, TOP + 22), (x2, TOP + 22))
    text(middle, TOP + 22 - 8, forward, 'mono', CODE, MUTED, 'middle')
    arrow((x2, BOTTOM - 22), (x1, BOTTOM - 22))
    text(middle, BOTTOM - 22 + 17, backward, 'mono', CODE, MUTED, 'middle')

# serializing and deserializing run both steps
first, last = center_x(0), center_x(len(BOXES) - 1)
arrow((first, TOP - ARROW_GAP), (first, TOP - OUTER), (last, TOP - OUTER), (last, TOP - ARROW_GAP))
text(WIDTH / 2, TOP - OUTER - 8, WHOLE[0], 'mono', CODE, anchor='middle')
arrow((last, BOTTOM + ARROW_GAP), (last, BOTTOM + OUTER), (first, BOTTOM + OUTER), (first, BOTTOM + ARROW_GAP))
text(WIDTH / 2, BOTTOM + OUTER + 17, WHOLE[1], 'mono', CODE, anchor='middle')

save(
    HEIGHT,
    'The two steps of the serialization process',
    'Serializing an object takes two steps: it is first normalized into an array, which is then encoded '
    'into a format such as JSON, XML, CSV or YAML. Deserializing follows the opposite path: the format '
    'is decoded into an array, which is then denormalized into an object.',
)
