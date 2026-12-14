# /// script
# requires-python = ">=3.11"
# dependencies = ["uharfbuzz==0.57.0"]
# ///
"""The request-response lifecycle of HttpKernel (components/http_kernel.rst).

Run: uv run _images/sources/components/http_kernel/http-workflow.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(next(p for p in Path(__file__).resolve().parents if (p / 'toolkit.py').exists())))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from toolkit import *  # noqa: E402,F403
from _workflow import *  # noqa: E402,F403

TOP = MARGIN + 10                  # room for the step circles
HEIGHT = TOP + LIFECYCLE_H + MARGIN

Lifecycle(TOP).draw()

save(
    HEIGHT,
    'The request-response lifecycle of HttpKernel',
    'HttpKernel turns a Request into a Response in eight steps: the kernel.request event, resolving the '
    'controller, the kernel.controller event, resolving the controller arguments, calling the controller, '
    'the kernel.view event, the kernel.response event and, once the response has been sent, the '
    'kernel.terminate event. If a kernel.request listener or the controller returns a Response, the '
    'process jumps directly to the kernel.response event.',
)
