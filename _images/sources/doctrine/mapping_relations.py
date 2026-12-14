# /// script
# requires-python = ">=3.11"
# dependencies = ["uharfbuzz==0.57.0"]
# ///
"""How Doctrine maps two related objects to two related tables (doctrine/associations.rst).

Run: uv run _images/sources/doctrine/mapping_relations.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(next(p for p in Path(__file__).resolve().parents if (p / 'toolkit.py').exists())))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from toolkit import *  # noqa: E402,F403
from _mapping import *  # noqa: E402,F403

OBJECT_W = 230
TABLES_GAP = 80                            # between the two tables
LEFT = (WIDTH - PRODUCT_TABLE_W - TABLES_GAP - CATEGORY_TABLE_W) / 2
CATEGORY_X = LEFT + PRODUCT_TABLE_W + TABLES_GAP
PRODUCT_OBJECT_X = LEFT + (PRODUCT_TABLE_W - OBJECT_W) / 2
OBJECTS_TOP = MARGIN + 24
DOCTRINE_H = 62                            # room for the arrows between the objects and the tables
ARROW_GAP = 6

# the objects: the product holds a reference to its category
product, category = PRODUCTS[KEYBOARD], CATEGORIES[PERIPHERALS]
lines = draw_object(PRODUCT_OBJECT_X, OBJECTS_TOP, OBJECT_W, 'Product object',
                    [('id', product[0], INK), ('name', product[1], INK), ('price', product[2], INK),
                     ('category', 'Category', EMERALD.text)], BLUE)
objects_bottom = OBJECTS_TOP + 24 + 4 * LINE_H
draw_object(CATEGORY_X, OBJECTS_TOP, CATEGORY_TABLE_W, 'Category object',
            [('id', category[0], INK), ('name', category[1], INK)], EMERALD, value_x=62)
turn_x = (PRODUCT_OBJECT_X + OBJECT_W + CATEGORY_X) / 2
category_cy = OBJECTS_TOP + (24 + 2 * LINE_H) / 2
arrow((PRODUCT_OBJECT_X + OBJECT_W + ARROW_GAP, lines[3]), (turn_x, lines[3]), (turn_x, category_cy),
      (CATEGORY_X - ARROW_GAP, category_cy))

# the tables: the row of the product stores the id of the row of its category
title_y = objects_bottom + DOCTRINE_H + 14
products = draw_table(LEFT, title_y, PRODUCT_TABLE_W, 'product table', PRODUCT_COLUMNS, PRODUCT_COLUMN_X,
                      PRODUCTS, KEYBOARD, BLUE)
categories = draw_table(CATEGORY_X, title_y, CATEGORY_TABLE_W, 'category table', CATEGORY_COLUMNS,
                        CATEGORY_COLUMN_X, CATEGORIES, PERIPHERALS, EMERALD)
turn_x = LEFT + PRODUCT_TABLE_W + TABLES_GAP / 2
arrow((LEFT + PRODUCT_TABLE_W + ARROW_GAP, products[KEYBOARD]), (turn_x, products[KEYBOARD]),
      (turn_x, categories[PERIPHERALS]), (CATEGORY_X - ARROW_GAP, categories[PERIPHERALS]))

# Doctrine moves the data in both directions
x, y1, y2 = WIDTH / 2, objects_bottom + ARROW_GAP + 4, title_y - 14 - ARROW_GAP - 4
arrow((x - 6, y1), (x - 6, y2))
arrow((x + 6, y2), (x + 6, y1))
text(x + 22, baseline((y1 + y2) / 2, 13.5), 'Doctrine', 'sans-bold', 13.5)

HEIGHT = title_y + table_height(PRODUCTS) + MARGIN
save(
    HEIGHT,
    'Doctrine maps related objects to related tables',
    'A Product object holds a reference to a Category object. Doctrine stores them in the product and '
    'category database tables: the category_id column of the product row contains the id of the row of '
    'its category.',
)
