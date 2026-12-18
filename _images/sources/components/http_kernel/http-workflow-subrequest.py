# /// script
# requires-python = ">=3.11"
# dependencies = ["uharfbuzz==0.57.0"]
# ///
"""How a sub request goes through the HttpKernel lifecycle (components/http_kernel.rst).

Run: uv run _images/sources/components/http_kernel/http-workflow-subrequest.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(next(p for p in Path(__file__).resolve().parents if (p / 'toolkit.py').exists())))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from toolkit import *  # noqa: E402,F403
from _workflow import *  # noqa: E402,F403

SUB_REQUEST, SUB_RESPONSE = 'Sub Request', 'Sub Response'
SUB_PILL_W = 116
TOP = MARGIN + 10 + ROW            # the kernel.exception event is drawn above the lifecycle
BAND = 46                          # room below the lifecycle for the sub request
HEIGHT = TOP + LIFECYCLE_H + BAND + MARGIN

lifecycle = Lifecycle(TOP)
lifecycle.draw()
lifecycle.draw_exception()
box = lifecycle.box

# the controller (5) creates a sub request, which enters the lifecycle at step 1
band_cy = TOP + LIFECYCLE_H + BAND - PILL_H / 2
pill_x = (box(1)[0] + box(5)[2]) / 2 - SUB_PILL_W / 2
rail_x = (MARGIN + PILL_W + box(1)[0]) / 2
enter_y = box(1)[3] + 12
lifecycle.pill(pill_x, band_cy, SUB_REQUEST, SUB_PILL_W)
arrow((box(5)[2], box(5)[1] + BOX_H + GAP), (box(5)[2], band_cy), (pill_x + SUB_PILL_W + GAP, band_cy), dashed=True)
arrow((pill_x - GAP, band_cy), (rail_x, band_cy), (rail_x, enter_y), (box(1)[0] - GAP, enter_y), dashed=True)

# ... and its response goes back to the controller after step 7
leave_x, return_x, turn_y = box(7)[0] + 46, box(5)[2] + 16, box(3)[1] - 2
arrow((leave_x, box(7)[1] + BOX_H + GAP), (leave_x, turn_y), (return_x, turn_y), (return_x, box(5)[1] - GAP), dashed=True)
lifecycle.pill((leave_x + return_x) / 2 - SUB_PILL_W / 2, turn_y, SUB_RESPONSE, SUB_PILL_W)

save(
    HEIGHT,
    'How a sub request goes through the HttpKernel lifecycle',
    'The request-response lifecycle of HttpKernel with a sub request created by the controller: the sub '
    'request enters the lifecycle at the kernel.request event, like the main request, and after the '
    'kernel.response event its response goes back to the controller that created it.',
)
