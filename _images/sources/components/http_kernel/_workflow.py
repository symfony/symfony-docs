"""Shared drawing code of the three HttpKernel lifecycle images.

This is not an image script: the modules whose name starts with an underscore
hold the code shared by several image scripts of the same folder.
"""
from toolkit import *  # noqa: F403

EVENT, KERNEL, CONTROLLER, ERROR = BLUE, NEUTRAL, EMERALD, ROSE

# the numbers match the sections of the page that explain each step
STEPS = {  # number: (label, hue, column, row)
    1: ('kernel.request', EVENT, 0, 0),
    2: ('Resolve controller', KERNEL, 0, 1),
    3: ('kernel.controller', EVENT, 0, 2),
    4: ('Resolve arguments', KERNEL, 0, 3),
    5: ('Call controller', CONTROLLER, 1, 3),
    6: ('kernel.view', EVENT, 2, 3),
    7: ('kernel.response', EVENT, 2, 0),
    8: ('kernel.terminate', EVENT, 3, 1),
    9: ('kernel.exception', ERROR, 2, -1),  # only in the images that show how exceptions are handled
}
SHORTCUT = 'Response'  # label of the arrows that skip steps when a Response already exists

BOX_W, BOX_H = 150, 44
PILL_W, PILL_H = 90, 30            # the Request and Response messages
ROW_GAP = 30
ROW = BOX_H + ROW_GAP
GAP = 6                            # distance between an arrow and the box it touches
COLUMNS = [128, 328, 528, WIDTH - MARGIN - BOX_W]  # left edge of each column of boxes
LIFECYCLE_H = 4 * BOX_H + 3 * ROW_GAP


class Lifecycle:
    """Draws the lifecycle with the first row of boxes starting at ``top``."""

    def __init__(self, top):
        self.top = top

    def box(self, number):
        """Returns the left, top, center x and center y of the box of a step."""
        label, hue, column, row = STEPS[number]
        left, top = COLUMNS[column], self.top + row * ROW
        return left, top, left + BOX_W / 2, top + BOX_H / 2

    def draw_step(self, number):
        label, hue, column, row = STEPS[number]
        left, top, cx, cy = self.box(number)
        cell(left, top, BOX_W, BOX_H, hue)
        step(left, top, number)
        if hue in (EVENT, ERROR):
            text(cx, baseline(cy, 12.5), label, 'mono', 12.5, hue.text, 'middle')
        else:
            text(cx, baseline(cy, 14), label, 'sans-medium', 14, anchor='middle')

    def pill(self, x, cy, label, width=PILL_W):
        rect(x, cy - PILL_H / 2, width, PILL_H, PILL_H / 2, INK)
        text(x + width / 2, baseline(cy, 13.5), label, 'sans-bold', 13.5, PANEL, 'middle')

    def draw(self):
        box = self.box
        for number in range(1, 9):
            self.draw_step(number)

        # Request -> 1 ... 7 -> Response -> 8
        first_cy, request_x, response_x = box(1)[3], MARGIN, WIDTH - MARGIN - PILL_W
        self.pill(request_x, first_cy, 'Request')
        self.pill(response_x, first_cy, 'Response')
        arrow((request_x + PILL_W + GAP, first_cy), (box(1)[0] - GAP, first_cy))
        arrow((box(7)[0] + BOX_W + GAP, first_cy), (response_x - GAP, first_cy))
        arrow((response_x + PILL_W / 2, first_cy + PILL_H / 2 + GAP), (response_x + PILL_W / 2, box(8)[1] - GAP))

        # 1 -> 2 -> 3 -> 4 (down), 4 -> 5 -> 6 (right), 6 -> 7 (up)
        for number in (1, 2, 3):
            arrow((box(number)[2], box(number)[1] + BOX_H + GAP), (box(number)[2], box(number + 1)[1] - GAP))
        for number in (4, 5):
            arrow((box(number)[0] + BOX_W + GAP, box(number)[3]), (box(number + 1)[0] - GAP, box(number)[3]))
        arrow((box(6)[2], box(6)[1] - GAP), (box(6)[2], box(7)[1] + BOX_H + GAP))

        # shortcuts to 7 when a listener of 1 or the controller (5) return a Response
        arrow((box(1)[0] + BOX_W + GAP, first_cy), (box(7)[0] - GAP, first_cy))
        text((box(1)[0] + BOX_W + box(7)[0]) / 2, first_cy - 8, SHORTCUT, 'mono', 12, MUTED, 'middle')
        turn_y, enter_x = box(2)[3], box(7)[0] + 30
        arrow((box(5)[2], box(5)[1] - GAP), (box(5)[2], turn_y), (enter_x, turn_y), (enter_x, box(7)[1] + BOX_H + GAP))
        text((box(5)[2] + enter_x) / 2, turn_y - 8, SHORTCUT, 'mono', 12, MUTED, 'middle')

    def draw_exception(self):
        """Draws the event dispatched when an exception is thrown in any of the steps."""
        box = self.box
        self.draw_step(9)
        cy = box(9)[3]
        arrow((box(1)[0], cy), (box(9)[0] - GAP, cy), dashed=True)
        text((box(1)[0] + box(9)[0]) / 2, cy - 8, 'Exception', 'mono', 12, MUTED, 'middle')
        arrow((box(9)[2], box(9)[1] + BOX_H + GAP), (box(9)[2], box(7)[1] - GAP))
