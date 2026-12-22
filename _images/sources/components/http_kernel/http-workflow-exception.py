# /// script
# requires-python = ">=3.11"
# dependencies = ["uharfbuzz==0.57.0"]
# ///
"""How HttpKernel handles the exceptions thrown during the lifecycle (components/http_kernel.rst).

Run: uv run _images/sources/components/http_kernel/http-workflow-exception.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(next(p for p in Path(__file__).resolve().parents if (p / 'toolkit.py').exists())))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from toolkit import *  # noqa: E402,F403
from _workflow import *  # noqa: E402,F403

TOP = MARGIN + 10 + ROW            # the kernel.exception event is drawn above the lifecycle
HEIGHT = TOP + LIFECYCLE_H + MARGIN

lifecycle = Lifecycle(TOP)
lifecycle.draw()
lifecycle.draw_exception()

save(
    HEIGHT,
    'How HttpKernel handles exceptions',
    'The request-response lifecycle of HttpKernel with a ninth step: when an exception is thrown in any '
    'of the other steps, the kernel.exception event is dispatched to create a Response, which continues '
    'with the kernel.response event.',
)
