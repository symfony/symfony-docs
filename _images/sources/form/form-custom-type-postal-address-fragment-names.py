# /// script
# requires-python = ">=3.11"
# dependencies = ["uharfbuzz==0.57.0"]
# ///
"""The Twig block names of some parts of the postal address form type (form/create_custom_field_type.rst).

Run: uv run _images/sources/form/form-custom-type-postal-address-fragment-names.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(next(p for p in Path(__file__).resolve().parents if (p / 'toolkit.py').exists())))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from toolkit import *  # noqa: E402,F403
from _postal_address import FORM_H, FORM_W, draw  # noqa: E402

# the block that renders each part when the type is used in the "address" field of a form called "order"
ROW = 'postal_address_row'
HELP = '_order_address_addressLine1_help'
WIDGET = '_order_address_state_widget'
LABEL = '_order_address_zipCode_label'

LEFT = MARGIN + 16
TOP = MARGIN + 28                  # room for the name of the block of the whole form
BELOW = 40                         # room below the form for the name of a block
HEIGHT = TOP + FORM_H + BELOW + MARGIN
BRACKET, LEADER = 6, 26            # length of the ends of a bracket and of the line that goes to its label
CODE = 11.5

parts = draw(LEFT, TOP)

# the whole form: the name sits on its top left corner
text(LEFT, TOP - 14, ROW, 'mono', CODE)
path(f'M{LEFT + 12} {TOP - 8}v8')

# on the right, a bracket for each part that reaches that side of the form
x = LEFT + FORM_W + 14
for name, block in (('line1_help', HELP), ('state_widget', WIDGET)):
    left, top, right, bottom = parts[name]
    cy = (top + bottom) / 2
    path(f'M{x} {top}h{BRACKET}V{bottom}h{-BRACKET}')
    path(f'M{x + BRACKET} {cy:g}h{LEADER}')
    width = text(x + BRACKET + LEADER + 8, baseline(cy, CODE), block, 'mono', CODE)
    assert x + BRACKET + LEADER + 8 + width <= WIDTH - MARGIN, f'"{block}" does not fit'

# below, the label of the ZIP code
left, top, right, bottom = parts['zip_label']
cx, y = (left + right) / 2, TOP + FORM_H + BELOW - 12
path(f'M{left} {bottom + 4}v{BRACKET}H{right}v{-BRACKET}')
path(f'M{cx:g} {bottom + 4 + BRACKET}V{y - 14}')
text(max(MARGIN, cx - 97), y, LABEL, 'mono', CODE)

save(
    HEIGHT,
    'The Twig block names of the postal address form type',
    'The form of the postal address type with the names of the Twig blocks that render some of its parts: '
    'postal_address_row for the whole form, _order_address_addressLine1_help for the help message of the '
    'first address line, _order_address_state_widget for the input of the state and '
    '_order_address_zipCode_label for the label of the ZIP code.',
)
