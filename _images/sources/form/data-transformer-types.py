# /// script
# requires-python = ">=3.11"
# dependencies = ["uharfbuzz==0.57.0"]
# ///
"""The three formats of the data of a form and the transformers that convert them (form/data_transformers.rst).

Run: uv run _images/sources/form/data-transformer-types.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(next(p for p in Path(__file__).resolve().parents if (p / 'toolkit.py').exists())))
from toolkit import *  # noqa: E402,F403

# --- content ------------------------------------------------------------------
DATA = [('Model data', BLUE), ('Norm data', NEUTRAL), ('View data', EMERALD)]
TRANSFORMERS = ['Model transformer', 'View transformer']  # each one converts between two consecutive formats
FORWARD, BACKWARD = 'transform()', 'reverseTransform()'

# --- layout ---------------------------------------------------------------------
BOX_W, BOX_H = 150, 76
GAP = 160                  # room between two boxes for the arrows and their labels
LEFT = (WIDTH - len(DATA) * BOX_W - (len(DATA) - 1) * GAP) / 2
TOP = MARGIN
HEIGHT = TOP + BOX_H + MARGIN
CY = TOP + BOX_H / 2
ARROW_GAP = 6              # distance between an arrow and the box it touches
OFFSET = 16                # distance from the center to each arrow
CODE = 12

for i, (label, hue) in enumerate(DATA):
    x = LEFT + i * (BOX_W + GAP)
    cell(x, TOP, BOX_W, BOX_H, hue)
    text(x + BOX_W / 2, baseline(CY, 15), label, 'sans-medium', 15, anchor='middle')

for i, transformer in enumerate(TRANSFORMERS):
    x1 = LEFT + i * (BOX_W + GAP) + BOX_W + ARROW_GAP
    x2 = x1 + GAP - 2 * ARROW_GAP
    middle = (x1 + x2) / 2
    arrow((x1, CY - OFFSET), (x2, CY - OFFSET))
    arrow((x2, CY + OFFSET), (x1, CY + OFFSET))
    text(middle, baseline(CY, 13), transformer, 'sans-bold', 13, anchor='middle')
    text(middle, CY - OFFSET - 8, FORWARD, 'mono', CODE, MUTED, 'middle')
    width = text(middle, CY + OFFSET + 17, BACKWARD, 'mono', CODE, MUTED, 'middle')
    assert width <= GAP - 16, f'"{BACKWARD}" does not fit between the boxes'

save(
    HEIGHT,
    'Model and view data transformers',
    'The data of a form has three formats: model data, norm data and view data. The model transformer '
    'converts model data into norm data with transform() and back with reverseTransform(). The view '
    'transformer does the same between norm data and view data.',
)
