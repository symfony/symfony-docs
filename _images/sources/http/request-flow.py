# /// script
# requires-python = ">=3.11"
# dependencies = ["uharfbuzz==0.57.0"]
# ///
"""How a Symfony application turns requests into responses
(introduction/http_fundamentals.rst and introduction/from_flat_php_to_symfony.rst).

Run: uv run _images/sources/http/request-flow.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(next(p for p in Path(__file__).resolve().parents if (p / 'toolkit.py').exists())))
from toolkit import *  # noqa: E402,F403

# --- content ------------------------------------------------------------------
PAGES = [('/', 'homepage()'), ('/contact', 'contact()'), ('/blog', 'blog()')]  # (URL, controller)
REQUEST, RESPONSE = 'Request', 'Response'
FRONT_CONTROLLER = ('Front controller', 'public/index.php')
KERNEL = ('Symfony Kernel', 'src/Kernel.php')
ROUTING = 'Routing'
TO_ROUTING, FROM_ROUTING = 'URI', 'Controller'

# --- layout ---------------------------------------------------------------------
PILL_W, PILL_H = 90, 30
BOX_H, ROW = 44, 72                # height of the boxes and distance between rows
FRONT_X, FRONT_W = 130, 130
KERNEL_X, KERNEL_W = 300, 140
CONTROLLER_X, CONTROLLER_W = 506, 140
RESPONSE_X = WIDTH - MARGIN - PILL_W
GAP = 6                            # distance between an arrow and the box it touches
ROUTING_Y = MARGIN + 2 * ROW + 18
HEIGHT = ROUTING_Y + BOX_H + MARGIN
MIDDLE = MARGIN + ROW + BOX_H / 2  # vertical center of the row of the front controller and the kernel


def pill(x, cy, label):
    rect(x, cy - PILL_H / 2, PILL_W, PILL_H, PILL_H / 2, INK)
    text(x + PILL_W / 2, baseline(cy, 13.5), label, 'sans-bold', 13.5, PANEL, 'middle')


def box(x, y, width, label, hue, file=None):
    cell(x, y, width, BOX_H, hue)
    text(x + width / 2, baseline(y + BOX_H / 2, 14), label, 'sans-medium', 14, anchor='middle')
    if file:
        text(x + width / 2, y - 8, file, 'mono', 12, MUTED, 'middle')


def join(x1, y1, x2, y2):
    """Draws a line with a rounded corner from (x1, y1) to the vertical line at x2, ending at y2."""
    turn = 6 if y2 > y1 else -6
    path(f'M{x1} {y1:g}H{x2 - 6}Q{x2} {y1:g} {x2} {y1 + turn:g}V{y2:g}')


# every request goes through the same front controller, which boots the kernel
merge_x = (MARGIN + PILL_W + FRONT_X) / 2
split_x = (KERNEL_X + KERNEL_W + CONTROLLER_X) / 2
for i, (url, controller) in enumerate(PAGES):
    cy = MARGIN + i * ROW + BOX_H / 2
    pill(MARGIN, cy, REQUEST)
    text(MARGIN + PILL_W / 2, cy + PILL_H / 2 + 15, url, 'mono', 12, MUTED, 'middle')
    if cy == MIDDLE:
        arrow((MARGIN + PILL_W + GAP, cy), (FRONT_X - GAP, cy))
        arrow((KERNEL_X + KERNEL_W + GAP, cy), (CONTROLLER_X - GAP, cy))
    else:
        join(MARGIN + PILL_W + GAP, cy, merge_x, MIDDLE)
        arrow((split_x, MIDDLE), (split_x, cy), (CONTROLLER_X - GAP, cy))

    # ... and the controller of each page returns a response
    cell(CONTROLLER_X, cy - BOX_H / 2, CONTROLLER_W, BOX_H, EMERALD)
    text(CONTROLLER_X + CONTROLLER_W / 2, baseline(cy, 12.5), controller, 'mono', 12.5, EMERALD.text, 'middle')
    arrow((CONTROLLER_X + CONTROLLER_W + GAP, cy), (RESPONSE_X - GAP, cy))
    pill(RESPONSE_X, cy, RESPONSE)

box(FRONT_X, MIDDLE - BOX_H / 2, FRONT_W, FRONT_CONTROLLER[0], NEUTRAL, FRONT_CONTROLLER[1])
box(KERNEL_X, MIDDLE - BOX_H / 2, KERNEL_W, KERNEL[0], BLUE, KERNEL[1])
arrow((FRONT_X + FRONT_W + GAP, MIDDLE), (KERNEL_X - GAP, MIDDLE))

# the kernel asks the routing which controller handles the URI of the request
box(KERNEL_X, ROUTING_Y, KERNEL_W, ROUTING, BLUE)
kernel_bottom, center = MIDDLE + BOX_H / 2, KERNEL_X + KERNEL_W / 2
arrow((center - 14, kernel_bottom + GAP), (center - 14, ROUTING_Y - GAP))
arrow((center + 14, ROUTING_Y - GAP), (center + 14, kernel_bottom + GAP))
label_y = baseline((kernel_bottom + ROUTING_Y) / 2, 12)
text(center - 14 - 8, label_y, TO_ROUTING, 'sans', 12, MUTED, 'end')
text(center + 14 + 8, label_y, FROM_ROUTING, 'sans', 12, MUTED)

save(
    HEIGHT,
    'The flow of a request in a Symfony application',
    'Three requests, for the URLs /, /contact and /blog, go through the same front controller '
    '(public/index.php), which boots the Symfony kernel (src/Kernel.php). The kernel uses the routing to '
    'find the controller that matches the URI of each request (homepage(), contact() or blog()) and that '
    'controller returns the response.',
)
