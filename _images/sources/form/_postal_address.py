"""Shared drawing code of the two images that show the postal address form type.

This is not an image script: the modules whose name starts with an underscore
hold the code shared by several image scripts of the same folder.
"""
from toolkit import *  # noqa: F403

FORM_W, FORM_H = 470, 250
PAD = 20
LABEL_W = 100                      # the labels are right-aligned in a column of this width
INPUT_H = 34
INPUT_X = PAD + LABEL_W + 10       # left edge of the inputs, relative to the form
INPUT_W = FORM_W - PAD - INPUT_X   # width of the inputs that take a whole row

# (label, help) of each field
LINE_1 = ('Address line 1', 'Street address, P.O. box, company name')
LINE_2 = ('Address line 2', 'Apartment, suite, unit, building, floor')
CITY, STATE, ZIP = 'City', 'State', 'ZIP Code'


def draw(x, top):
    """Draws the form and returns the position (left, top, right, bottom) of the parts used by the callouts."""
    panel(x, top, FORM_W, FORM_H)
    parts = {'row': (x, top, x + FORM_W, top + FORM_H)}

    def field(label, y, input_x, width, label_right):
        cell(x + input_x, y, width, INPUT_H, NEUTRAL)
        label_width = text(x + label_right, baseline(y + INPUT_H / 2, 13.5), label, 'sans-bold', 13.5, anchor='end')
        return ((x + label_right - label_width, y + 8, x + label_right, y + INPUT_H - 8),
                (x + input_x, y, x + input_x + width, y + INPUT_H))

    y = top + 18
    for name, (label, help_text) in (('line1', LINE_1), ('line2', LINE_2)):
        field(label, y, INPUT_X, INPUT_W, PAD + LABEL_W)
        width = text(x + INPUT_X, y + INPUT_H + 16, help_text, 'sans', 12, MUTED)
        assert width <= INPUT_W, f'"{help_text}" does not fit under its input'
        parts[f'{name}_help'] = (x + INPUT_X, y + INPUT_H + 5, x + INPUT_X + width, y + INPUT_H + 20)
        y += INPUT_H + 32

    field(CITY, y, INPUT_X, 150, PAD + LABEL_W)
    state_x = FORM_W - PAD - 108
    parts['state_label'], parts['state_widget'] = field(STATE, y, state_x, 108, state_x - 10)
    y += INPUT_H + 14
    parts['zip_label'], parts['zip_widget'] = field(ZIP, y, INPUT_X, 100, PAD + LABEL_W)
    return parts
