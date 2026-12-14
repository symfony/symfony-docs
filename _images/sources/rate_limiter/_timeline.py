"""Shared content and drawing code of the images that show a rate limiter over time.

This is not an image script: the modules whose name starts with an underscore
hold the code shared by several image scripts of the same folder.
"""
from toolkit import *  # noqa: F403

# --- content ------------------------------------------------------------------
# all the images show the same requests, so the results of the rate limiters can be compared
START, INTERVAL = 10 * 60, 15  # the first column is 10:00 and there is a column every 15 minutes
HITS = [0, 1, 0, 2, 3, 0, 1, 3, 0, 2, 1, 0, 0, 0, 0]  # requests received in each interval
WINDOW = 4                     # length of a window in columns (1 hour)
WINDOW_LABEL = '1 hour'
LEGEND = [(BLUE, 'Accepted'), (ROSE, 'Rejected')]

# --- layout ---------------------------------------------------------------------
PITCH = 48                     # distance between two columns
CELL_W, CELL_H, CELL_GAP = 30, 26, 4
FIRST_X = (WIDTH - PITCH * (len(HITS) - 1)) / 2  # center of the first column
LEGEND_CY = MARGIN + 10

# the images that show windows have a band behind the columns and a label above it
ROWS = 3                       # tallest column
LABEL_Y = LEGEND_CY + 30       # baseline of the labels of the windows
BAND_TOP = LABEL_Y + 8
TOP = BAND_TOP + 8
BOTTOM = TOP + ROWS * (CELL_H + CELL_GAP) - CELL_GAP
BAND_BOTTOM = BOTTOM + 8
AXIS_Y = BAND_BOTTOM + 12
HEIGHT = AXIS_Y + 34 + MARGIN


def draw_legend(items):
    """Draws the legend above the first column; items is a list of (hue, label)."""
    x = FIRST_X - CELL_W / 2
    for hue, label in items:
        rect(x, LEGEND_CY - 7, 14, 14, 3, hue.fill, hue.line)
        x += 14 + 7 + text(x + 14 + 7, baseline(LEGEND_CY, 12), label, 'sans', 12, MUTED) + 22


def draw_window(first):
    """Draws the window that starts in the given column; returns its right side and its vertical center."""
    x = FIRST_X + first * PITCH - PITCH / 2 + 2
    width, height = WINDOW * PITCH - 4, BAND_BOTTOM - BAND_TOP
    rect(x, BAND_TOP, width, height, 8, EMERALD.fill)
    path(f'M{x + 8} {BAND_TOP}h{width - 16}q8 0 8 8v{height - 16}q0 8 -8 8h{-(width - 16)}q-8 0 -8 -8'
         f'v{-(height - 16)}q0 -8 8 -8Z', EMERALD.line, dashed=True)
    text(x + width / 2, LABEL_Y, WINDOW_LABEL, 'sans', 12, EMERALD.text, 'middle')
    return x + width, (BAND_TOP + BAND_BOTTOM) / 2


def draw_column(i, hues, bottom, axis_y):
    """Draws a column and its mark on the time axis.

    hues has the hue of each cell, from bottom to top; None draws an empty place instead of a cell.
    """
    cx = FIRST_X + i * PITCH
    for slot, hue in enumerate(hues):
        x, y = cx - CELL_W / 2, bottom - CELL_H - slot * (CELL_H + CELL_GAP)
        if hue is None:
            r, w, h = 4, CELL_W - 1, CELL_H - 1
            path(f'M{x + .5 + r} {y + .5}h{w - 2 * r}q{r} 0 {r} {r}v{h - 2 * r}q0 {r} {-r} {r}h{-(w - 2 * r)}'
                 f'q{-r} 0 {-r} {-r}v{-(h - 2 * r)}q0 {-r} {r} {-r}Z', HAIRLINE, 1, dashed=True)
        else:
            cell(x, y, CELL_W, CELL_H, hue)

    # the time is shown every two columns
    labeled = i % 2 == 0
    path(f'M{cx:g} {axis_y - (5 if labeled else 3)}v{10 if labeled else 6}')
    if labeled:
        minutes = START + i * INTERVAL
        text(cx, axis_y + 24, f'{minutes // 60}:{minutes % 60:02d}', 'mono', 12, NEUTRAL.text, 'middle')


def draw_axis(axis_y):
    """Draws the line of the time axis; call it after drawing all the columns."""
    path(f'M{FIRST_X - PITCH / 2:g} {axis_y}H{FIRST_X + (len(HITS) - .5) * PITCH:g}')
