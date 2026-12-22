# /// script
# requires-python = ">=3.11"
# dependencies = ["uharfbuzz==0.57.0"]
# ///
"""How Doctrine maps the properties of an object to the columns of a table (doctrine.rst).

Run: uv run _images/sources/doctrine/mapping_single_entity.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(next(p for p in Path(__file__).resolve().parents if (p / 'toolkit.py').exists())))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from toolkit import *  # noqa: E402,F403
from _mapping import *  # noqa: E402,F403

# at this point of the docs, the entity has no category yet
COLUMNS, COLUMN_X, TABLE_W = PRODUCT_COLUMNS[:3], [16, 70, 230], 330
ROWS = [row[:3] for row in PRODUCTS]
OBJECT_W, GAP = 210, 150                   # GAP is the room for the arrows
LEFT = (WIDTH - OBJECT_W - GAP - TABLE_W) / 2
TABLE_X = LEFT + OBJECT_W + GAP
TITLE_Y = MARGIN + 14
HEIGHT = TITLE_Y + table_height(ROWS) + MARGIN

centers = draw_table(TABLE_X, TITLE_Y, TABLE_W, 'product table', COLUMNS, COLUMN_X, ROWS, KEYBOARD, BLUE)

# the object is as tall as the table, header included
top = TITLE_Y + HEADER - 12
draw_object(LEFT, top, OBJECT_W, 'Product object', [(name, value, INK) for name, value in zip(COLUMNS, ROWS[KEYBOARD])],
            BLUE, HEIGHT - MARGIN - top)

# Doctrine moves the data in both directions
x1, x2, cy = LEFT + OBJECT_W + 6, TABLE_X - 6, centers[KEYBOARD]
arrow((x1, cy - 6), (x2, cy - 6))
arrow((x2, cy + 6), (x1, cy + 6))
text((x1 + x2) / 2, cy - 20, 'Doctrine', 'sans-bold', 13.5, anchor='middle')

save(
    HEIGHT,
    'Doctrine maps objects to database tables',
    'A Product object with the properties id, name and price next to the product database table, which '
    'has a column for each of those properties. Doctrine converts the object into a row of the table, '
    'and a row of the table into an object.',
)
