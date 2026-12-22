"""Shared drawing code of the two images that show the conversation between a browser and a server.

This is not an image script: the modules whose name starts with an underscore
hold the code shared by several image scripts of the same folder.
"""
from toolkit import *  # noqa: F403

CLIENT, SERVER = 'Browser', 'xkcd server'
REQUEST = "Hey! Can I see today's comic?"
WORK = 'Prepares the HTML'
RESPONSE = "Sure! Here's that page's HTML."

BOX_W, BOX_H = 170, 44
CLIENT_X, SERVER_X = 200, 600      # position of the vertical line of each participant
TOP = MARGIN
GAP = 6                            # distance between an arrow and the line it touches
REQUEST_Y = TOP + BOX_H + 50       # the message of the request
WORK_Y = REQUEST_Y + 26            # top of the box with the work done by the server
RESPONSE_Y = WORK_Y + BOX_H + 50   # the message of the response


def draw(with_response):
    """Draws the conversation and returns the height of the image."""
    bottom = (RESPONSE_Y if with_response else REQUEST_Y) + 30
    for x, label, hue in ((CLIENT_X, CLIENT, BLUE), (SERVER_X, SERVER, EMERALD)):
        path(f'M{x} {TOP + BOX_H}V{bottom}', HAIRLINE)
        cell(x - BOX_W / 2, TOP, BOX_W, BOX_H, hue)
        text(x, baseline(TOP + BOX_H / 2, 15), label, 'sans-medium', 15, anchor='middle')

    arrow((CLIENT_X + GAP, REQUEST_Y), (SERVER_X - GAP, REQUEST_Y))
    text((CLIENT_X + SERVER_X) / 2, REQUEST_Y - 10, REQUEST, 'sans', 14, anchor='middle')
    if with_response:
        cell(SERVER_X - BOX_W / 2, WORK_Y, BOX_W, BOX_H, EMERALD)
        width = text(SERVER_X, baseline(WORK_Y + BOX_H / 2, 13), WORK, 'sans', 13, anchor='middle')
        assert width <= BOX_W - 16, f'"{WORK}" does not fit in its box'
        arrow((SERVER_X - GAP, RESPONSE_Y), (CLIENT_X + GAP, RESPONSE_Y))
        text((CLIENT_X + SERVER_X) / 2, RESPONSE_Y - 10, RESPONSE, 'sans', 14, anchor='middle')
    return bottom + MARGIN
