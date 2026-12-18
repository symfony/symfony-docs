# /// script
# requires-python = ">=3.11"
# dependencies = ["uharfbuzz==0.57.0"]
# ///
"""Doctrine only queries the data of a related object when it is needed (doctrine/associations.rst).

Run: uv run _images/sources/doctrine/mapping_relations_proxy.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(next(p for p in Path(__file__).resolve().parents if (p / 'toolkit.py').exists())))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from toolkit import *  # noqa: E402,F403
from _mapping import *  # noqa: E402,F403

FIND, LAZY = 'find($id)', 'getCategory()->getName()'  # the code that triggers each query
OBJECT_W = 230
OBJECT_X = WIDTH - MARGIN - OBJECT_W
ARROW_GAP = 6
TITLE_Y = MARGIN + 14

# 1. finding a product only queries the product table
products = draw_table(MARGIN, TITLE_Y, PRODUCT_TABLE_W, 'product table', PRODUCT_COLUMNS, PRODUCT_COLUMN_X,
                      PRODUCTS, KEYBOARD, BLUE)
product = PRODUCTS[KEYBOARD]
product_top = TITLE_Y + 10
draw_object(OBJECT_X, product_top, OBJECT_W, 'Product object',
            [('id', product[0], INK), ('name', product[1], INK), ('price', product[2], INK),
             ('category', 'Category', EMERALD.text)], BLUE)
product_bottom = product_top + 24 + 4 * LINE_H
x1, x2 = MARGIN + PRODUCT_TABLE_W + ARROW_GAP, OBJECT_X - ARROW_GAP
arrow((x1, products[KEYBOARD]), (x2, products[KEYBOARD]))
step(x1 + 10, products[KEYBOARD], 1)
text((x1 + x2) / 2 + 10, products[KEYBOARD] - 9, FIND, 'mono', 12, anchor='middle')

# 2. the category table is only queried when the category of the product is used
title_y = product_bottom + 36 + 14
categories = draw_table(MARGIN, title_y, CATEGORY_TABLE_W, 'category table', CATEGORY_COLUMNS, CATEGORY_COLUMN_X,
                        CATEGORIES, PERIPHERALS, EMERALD)
category = CATEGORIES[PERIPHERALS]
category_h = 24 + 2 * LINE_H
category_top = max(product_bottom + 36, categories[PERIPHERALS] - category_h / 2)
draw_object(OBJECT_X, category_top, OBJECT_W, 'Category object',
            [('id', category[0], INK), ('name', category[1], INK)], EMERALD, value_x=62)
x1, cy = MARGIN + CATEGORY_TABLE_W + ARROW_GAP, categories[PERIPHERALS]
arrow((x1, cy), (x2, cy), dashed=True)
step(x1 + 10, cy, 2)
text((x1 + x2) / 2 + 10, cy - 9, LAZY, 'mono', 12, anchor='middle')

HEIGHT = max(category_top + category_h, title_y + table_height(CATEGORIES)) + MARGIN
save(
    HEIGHT,
    'Doctrine loads related objects lazily',
    'Finding a product only queries the product table to create the Product object. The category table '
    'is queried later, to create the Category object, when the code calls getCategory()->getName() on '
    'the product.',
)
