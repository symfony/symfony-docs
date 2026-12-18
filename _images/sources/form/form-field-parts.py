# /// script
# requires-python = ">=3.11"
# dependencies = ["uharfbuzz==0.57.0"]
# ///
"""The parts of a form field and the Twig function that renders each one
(form/form_customization.rst and form/form_themes.rst).

The field is drawn as the Bootstrap 5 form theme of Symfony renders it: label,
widget, help and errors, in that order (see bootstrap_5_layout.html.twig).

Run: uv run _images/sources/form/form-field-parts.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(next(p for p in Path(__file__).resolve().parents if (p / 'toolkit.py').exists())))
from toolkit import *  # noqa: E402,F403

# --- content ------------------------------------------------------------------
LABEL = 'Your Email'
VALUE = 'jane@example'
HELP = 'A confirmation message will be sent to this address'
ERROR = 'Provide a valid email address'

ROW = 'form_row()'
PARTS = [  # (Twig function, top, bottom) with positions relative to the top of the field
    ('form_label()', 16, 40),
    ('form_widget()', 48, 86),
    ('form_help()', 96, 116),
    ('form_errors()', 124, 144),
]

# --- layout ---------------------------------------------------------------------
FIELD_X, FIELD_W, FIELD_H = 190, 400, 160
TOP = MARGIN
PAD = 20                    # inner padding of the field
BRACKET = 6                 # length of the ends of a bracket
LEADER = 26                 # length of the line between a bracket and its label
CODE = 12.5                 # size of the function names
HEIGHT = TOP + FIELD_H + MARGIN


def middle(part):
    return TOP + (part[1] + part[2]) / 2


# the field, drawn as a browser would render it
panel(FIELD_X, TOP, FIELD_W, FIELD_H)
x = FIELD_X + PAD
text(x, baseline(middle(PARTS[0]), 15), LABEL, 'sans-bold', 15)

# an invalid widget is outlined with the color of the errors
rect(x, TOP + PARTS[1][1], FIELD_W - 2 * PAD, PARTS[1][2] - PARTS[1][1], RADIUS_CELL, NEUTRAL.fill, ROSE.line)
text(x + 12, baseline(middle(PARTS[1]), 14), VALUE, 'sans', 14)

width = text(x, baseline(middle(PARTS[2]), 12.5), HELP, 'sans', 12.5, MUTED)
assert width <= FIELD_W - 2 * PAD, 'the help message does not fit in the field'

text(x, baseline(middle(PARTS[3]), 12.5), ERROR, 'sans', 12.5, ROSE.text)

# on the right, one bracket per part with the function that renders it
right = FIELD_X + FIELD_W + 14
for function, top, bottom in PARTS:
    cy = TOP + (top + bottom) / 2
    path(f'M{right} {TOP + top}h{BRACKET}V{TOP + bottom}h{-BRACKET}')
    path(f'M{right + BRACKET} {cy:g}h{LEADER}')
    text(right + BRACKET + LEADER + 8, baseline(cy, CODE), function, 'mono', CODE)

# on the left, the bracket of the function that renders the complete field
left = FIELD_X - 14
cy = TOP + FIELD_H / 2
path(f'M{left} {TOP + 1}h{-BRACKET}V{TOP + FIELD_H - 1}h{BRACKET}')
path(f'M{left - BRACKET} {cy:g}h{-LEADER}')
text(left - BRACKET - LEADER - 8, baseline(cy, CODE), ROW, 'mono', CODE, anchor='end')

save(
    HEIGHT,
    'The parts of a form field',
    'A form field showing its label, the widget, a help message and an error message. The form_label(), '
    'form_widget(), form_help() and form_errors() functions render each of those parts, and form_row() '
    'renders all of them at once.',
)
