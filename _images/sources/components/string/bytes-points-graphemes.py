# /// script
# requires-python = ">=3.11"
# dependencies = ["uharfbuzz==0.57.0"]
# ///
"""Bytes, code points and grapheme clusters of "hello" and "नमस्ते" (string.rst).

Run: uv run _images/sources/components/string/bytes-points-graphemes.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(next(p for p in Path(__file__).resolve().parents if (p / 'toolkit.py').exists())))
from toolkit import *  # noqa: E402,F403

# subset of Noto Sans Devanagari Medium with only the characters of this image (see fonts/README.md)
add_font('devanagari', 'NotoSansDevanagari-Medium-subset.ttf')

# --- content ------------------------------------------------------------------
# grapheme clusters as defined by Unicode 15.1+ (rule GB9c keeps Indic
# conjuncts such as "स्ते" in a single cluster)
WORDS = [
    {'lang': 'English', 'script': 'latin', 'clusters': ['h', 'e', 'l', 'l', 'o']},
    {'lang': 'Hindi', 'script': 'devanagari', 'clusters': ['न', 'म', 'स्ते']},
]
ROWS = [
    ('Grapheme clusters', 'what you see', BLUE),
    ('Code points', 'what Unicode defines', EMERALD),
    ('Bytes', 'what UTF-8 stores', NEUTRAL),
]

# --- layout ---------------------------------------------------------------------
PANEL_GAP = 10      # between panels
PAD_X, PAD_TOP, PAD_BOTTOM = 18, 18, 22
X0 = 192            # left edge of the cells
CELL_W = 92         # width of a code point cell
GAP_IN = 4          # gap between code points of the same cluster
GAP_CLUSTER = 10    # gap between clusters
HEADER_H, HEADER_GAP = 46, 14
ROW_H, ROW_GAP = [48, 62, 34], 6
PANEL_H = PAD_TOP + HEADER_H + HEADER_GAP + sum(ROW_H) + 2 * ROW_GAP + PAD_BOTTOM
HEIGHT = MARGIN * 2 + PANEL_H * 2 + PANEL_GAP


def draw_word(top, word):
    script, clusters = word['script'], word['clusters']
    glyphs = 'devanagari' if script == 'devanagari' else 'sans-medium'
    panel(MARGIN, top, WIDTH - 2 * MARGIN, PANEL_H)

    # header: language tag + the word as it is written
    header_cy = top + PAD_TOP + HEADER_H / 2
    chip(MARGIN + PAD_X, header_cy, word['lang'])
    text(X0, baseline(header_cy, 34, script) + (1 if script == 'latin' else 0), ''.join(clusters),
         'devanagari' if script == 'devanagari' else 'display', 34)

    # row labels: number of items + name + hint
    row_y = [top + PAD_TOP + HEADER_H + HEADER_GAP]
    for height in ROW_H[:-1]:
        row_y.append(row_y[-1] + height + ROW_GAP)
    code_points = ''.join(clusters)
    counts = [len(clusters), len(code_points), len(code_points.encode('utf-8'))]
    number_right = MARGIN + PAD_X + 24
    for (label, hint, hue), y, height, count in zip(ROWS, row_y, ROW_H, counts):
        cy = y + height / 2
        text(number_right, cy + 7, str(count), 'sans-bold', 20, hue.text, 'end', features={'tnum': True})
        text(number_right + 8, cy - 2.5, label, 'sans-bold', 13.5)
        text(number_right + 8, cy + 13, hint, 'sans', 12, MUTED)

    # each cluster spans its code points, and each code point spans its bytes
    x = X0
    for cluster in clusters:
        cluster_w = len(cluster) * CELL_W + (len(cluster) - 1) * GAP_IN
        cell(x, row_y[0], cluster_w, ROW_H[0], BLUE)
        text(x + cluster_w / 2, baseline(row_y[0] + ROW_H[0] / 2, 25, script), cluster, glyphs, 25, anchor='middle')

        for i, char in enumerate(cluster):
            cx = x + i * (CELL_W + GAP_IN)
            cell(cx, row_y[1], CELL_W, ROW_H[1], EMERALD)
            text(cx + CELL_W / 2, baseline(row_y[1] + 21, 21, script), with_base(char), glyphs, 21, anchor='middle')
            text(cx + CELL_W / 2, row_y[1] + ROW_H[1] - 11.5, f'U+{ord(char):04X}', 'mono', 12.5, EMERALD.text, 'middle')

            cell(cx, row_y[2], CELL_W, ROW_H[2], NEUTRAL)
            data = char.encode('utf-8')
            byte_w = CELL_W / len(data)
            for j, value in enumerate(data):
                if j > 0:
                    path(f'M{cx + byte_w * j:g} {row_y[2] + 1}V{row_y[2] + ROW_H[2] - 1}', NEUTRAL.line)
                text(cx + byte_w * (j + .5), row_y[2] + ROW_H[2] / 2 + 4.5, str(value), 'mono', 12.5, NEUTRAL.text, 'middle')
        x += cluster_w + GAP_CLUSTER


draw_word(MARGIN, WORDS[0])
draw_word(MARGIN + PANEL_H + PANEL_GAP, WORDS[1])
save(
    HEIGHT,
    'Bytes, code points and grapheme clusters of the words "hello" and "नमस्ते"',
    'Each letter of the English word "hello" is one grapheme cluster made of one code point stored in one '
    'byte. The Hindi word "नमस्ते" has three grapheme clusters: "न" and "म" are made of one code point and '
    'three bytes each, whereas "स्ते" is made of four code points stored in twelve bytes.',
)
