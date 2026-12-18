# /// script
# requires-python = ">=3.11"
# dependencies = ["uharfbuzz==0.57.0"]
# ///
"""The events dispatched while a request is authenticated (security.rst).

Run: uv run _images/sources/security/security_events.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(next(p for p in Path(__file__).resolve().parents if (p / 'toolkit.py').exists())))
from toolkit import *  # noqa: E402,F403

# --- content ------------------------------------------------------------------
EVENT, METHOD = BLUE, NEUTRAL
LEGEND = [(EVENT, 'Event'), (METHOD, 'Authenticator method')]
REQUEST, RESPONSE = 'Request', 'Response'
EXCEPTION = 'AuthenticationException'

# the steps of a successful authentication: (label, hue, width); long event names take two lines
CAUGHT = 4  # an AuthenticationException thrown by authenticate() or by the first steps makes the authentication fail
STEPS = [
    (['Check passport'], EVENT, 116),
    (['createToken()'], METHOD, 106),
    (['Authentication', 'token created'], EVENT, 116),
    (['Authentication', 'success'], EVENT, 116),
    (['onAuthenticationSuccess()'], METHOD, 184),
]
FIRST = (['authenticate()'], METHOD, 116)
SUCCESS = (['Login success'], EVENT, 116)
FAILURE = [(['onAuthenticationFailure()'], METHOD, 184), (['Login failure'], EVENT, 116)]

# --- layout ---------------------------------------------------------------------
PILL_W, PILL_H = 90, 30
BOX_H, STEP_H = 44, 52             # the boxes of the main row are taller to fit two lines
STEP_GAP = 28
STEPS_W = sum(width for _, _, width in STEPS) + STEP_GAP * (len(STEPS) - 1)
AREA_PAD = 12                      # between the area of the exception and the boxes inside it
LEFT = (WIDTH - STEPS_W + AREA_PAD) / 2
GAP = 6                            # distance between an arrow and the box it touches
PILL_Y = MARGIN
FIRST_Y = PILL_Y + PILL_H + 22
STEPS_Y = FIRST_Y + BOX_H + 26
CAUGHT_W = sum(width for _, _, width in STEPS[:CAUGHT]) + STEP_GAP * (CAUGHT - 1)
AREA = (LEFT - AREA_PAD, FIRST_Y - 10, CAUGHT_W + AREA_PAD + STEP_GAP / 2, BOX_H + 26 + STEP_H + 22)
SUCCESS_Y = STEPS_Y + STEP_H + 38
FAILURE_Y = SUCCESS_Y + BOX_H + 26
HEIGHT = FAILURE_Y + BOX_H + MARGIN
CODE = 11.5


def box(x, y, height, label, hue, width):
    cell(x, y, width, height, hue)
    cx, cy = x + width / 2, y + height / 2
    if hue is METHOD:
        text(cx, baseline(cy, CODE), label[0], 'mono', CODE, hue.text, 'middle')
    else:
        for i, line in enumerate(label):
            text(cx, baseline(cy + (i - (len(label) - 1) / 2) * 17, 13.5), line, 'sans-medium', 13.5, anchor='middle')
    return cx, cy


def pill(cx, y, label):
    rect(cx - PILL_W / 2, y, PILL_W, PILL_H, PILL_H / 2, INK)
    text(cx, baseline(y + PILL_H / 2, 13.5), label, 'sans-bold', 13.5, PANEL, 'middle')


# legend
x = LEFT + STEPS_W
for hue, label in reversed(LEGEND):
    x -= text(x, baseline(PILL_Y + PILL_H / 2, 12), label, 'sans', 12, MUTED, 'end')
    rect(x - 21, PILL_Y + PILL_H / 2 - 7, 14, 14, 3, hue.fill, hue.line)
    x -= 21 + 22

# the area where an exception is turned into an authentication failure
ax, ay, aw, ah = AREA
path(f'M{ax + 8} {ay}h{aw - 16}q8 0 8 8v{ah - 16}q0 8 -8 8h{-(aw - 16)}q-8 0 -8 -8v{-(ah - 16)}q0 -8 8 -8Z',
     HAIRLINE, dashed=True)

# Request -> authenticate() -> the steps of the main row
first_cx, first_cy = box(LEFT, FIRST_Y, BOX_H, *FIRST)
pill(first_cx, PILL_Y, REQUEST)
arrow((first_cx, PILL_Y + PILL_H + GAP), (first_cx, FIRST_Y - GAP))
arrow((first_cx, FIRST_Y + BOX_H + GAP), (first_cx, STEPS_Y - GAP))
x, row_cy = LEFT, STEPS_Y + STEP_H / 2
for i, (label, hue, width) in enumerate(STEPS):
    last_cx, _ = box(x, STEPS_Y, STEP_H, label, hue, width)
    if i > 0:
        arrow((x - STEP_GAP + GAP, row_cy), (x - GAP, row_cy))
    x += width + STEP_GAP

# ... -> Login success -> Response
box(last_cx - SUCCESS[2] / 2, SUCCESS_Y, BOX_H, *SUCCESS)
arrow((last_cx, STEPS_Y + STEP_H + GAP), (last_cx, SUCCESS_Y - GAP))
failure_cy = FAILURE_Y + BOX_H / 2
pill(last_cx, failure_cy - PILL_H / 2, RESPONSE)
arrow((last_cx, SUCCESS_Y + BOX_H + GAP), (last_cx, failure_cy - PILL_H / 2 - GAP))

# an exception in any of the previous steps -> onAuthenticationFailure() -> Login failure -> Response
arrow((first_cx, ay + ah), (first_cx, FAILURE_Y - GAP), dashed=True)
text(first_cx + 12, baseline((ay + ah + FAILURE_Y) / 2, CODE), EXCEPTION, 'mono', CODE, MUTED)
x = LEFT
for i, (label, hue, width) in enumerate(FAILURE):
    box(x, FAILURE_Y, BOX_H, label, hue, width)
    if i > 0:
        arrow((x - STEP_GAP + GAP, failure_cy), (x - GAP, failure_cy))
    x += width + STEP_GAP
arrow((x - STEP_GAP + GAP, failure_cy), (last_cx - PILL_W / 2 - GAP, failure_cy))

save(
    HEIGHT,
    'The events dispatched during authentication',
    'When a request is authenticated, the authenticate() method of the authenticator is called, then the '
    'check passport event is dispatched, createToken() is called and the authentication token created and '
    'authentication success events are dispatched. If an AuthenticationException is thrown in any of those '
    'steps, onAuthenticationFailure() is called and the login failure event is dispatched. Otherwise, '
    'onAuthenticationSuccess() is called and the login success event is dispatched. Both cases end by '
    'returning the response.',
)
