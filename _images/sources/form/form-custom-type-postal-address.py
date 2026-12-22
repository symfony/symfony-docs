# /// script
# requires-python = ">=3.11"
# dependencies = ["uharfbuzz==0.57.0"]
# ///
"""The fields of the postal address form type (form/create_custom_field_type.rst).

Run: uv run _images/sources/form/form-custom-type-postal-address.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(next(p for p in Path(__file__).resolve().parents if (p / 'toolkit.py').exists())))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from toolkit import *  # noqa: E402,F403
from _postal_address import FORM_H, FORM_W, draw  # noqa: E402

FORM_TYPE = 'PostalAddressType'
LEFT = (WIDTH - FORM_W) / 2
TOP = MARGIN + 24                  # room for the name of the form type
HEIGHT = TOP + FORM_H + MARGIN

text(LEFT, TOP - 10, FORM_TYPE, 'mono', 12.5)
draw(LEFT, TOP)

save(
    HEIGHT,
    'The fields of the postal address form type',
    'A form with five text inputs: two address lines with a help message below each one, the city, '
    'the state and the ZIP code.',
)
