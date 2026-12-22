"""Shared drawing code of the images that show objects next to database tables.

This is not an image script: the modules whose name starts with an underscore
hold the code shared by several image scripts of the same folder.
"""
from toolkit import *  # noqa: F403

LINE_H = 26                       # height of each property of an object
ROW_H, ROW_GAP = 28, 4            # rows of a table
HEADER = 22                       # distance from the title of a table to the names of its columns
CODE = 12.5

# the same example data in all the images
PRODUCT_COLUMNS = ['id', 'name', 'price', 'category_id']
PRODUCTS = [['1', 'Mouse', '2499', '1'], ['2', 'Keyboard', '1999', '1'], ['3', 'Monitor', '15999', '2']]
PRODUCT_COLUMN_X = [16, 62, 160, 240]
PRODUCT_TABLE_W = 350
CATEGORY_COLUMNS = ['id', 'name']
CATEGORIES = [['1', 'Computer Peripherals'], ['2', 'Displays']]
CATEGORY_COLUMN_X = [16, 62]
CATEGORY_TABLE_W = 230
KEYBOARD, PERIPHERALS = 1, 0      # the rows stored in the objects


def draw_object(x, top, width, title, properties, hue, height=None, value_x=96):
    """Draws an object as a card with one line per property; returns the vertical center of each line."""
    height = height or 24 + len(properties) * LINE_H
    text(x, top - 10, title, 'sans-bold', 13.5)
    cell(x, top, width, height, hue)
    centers = []
    for i, (name, value, color) in enumerate(properties):
        cy = top + (height - len(properties) * LINE_H) / 2 + i * LINE_H + LINE_H / 2
        text(x + 16, baseline(cy, 12), name, 'mono', 12, MUTED)
        value_width = text(x + value_x, baseline(cy, CODE), value, 'mono', CODE, color)
        assert value_x + value_width <= width - 12, f'"{value}" does not fit in the object'
        centers.append(cy)
    return centers


def draw_table(x, title_y, width, title, columns, column_x, rows, mapped, hue):
    """Draws a table with one card per row; returns the vertical center of each row."""
    text(x, title_y, title, 'sans-bold', 13.5)
    for offset, name in zip(column_x, columns):
        text(x + offset, title_y + HEADER, name, 'mono', 12, MUTED)
    centers = []
    for i, row in enumerate(rows):
        y = title_y + HEADER + 8 + i * (ROW_H + ROW_GAP)
        cell(x, y, width, ROW_H, hue if i == mapped else NEUTRAL)
        for offset, value in zip(column_x, row):
            text(x + offset, baseline(y + ROW_H / 2, CODE), value, 'mono', CODE, INK if i == mapped else NEUTRAL.text)
        centers.append(y + ROW_H / 2)
    return centers


def table_height(rows):
    """Returns the distance from the title of a table to the bottom of its last row."""
    return HEADER + 8 + len(rows) * (ROW_H + ROW_GAP) - ROW_GAP
