# /// script
# requires-python = ">=3.11"
# dependencies = ["uharfbuzz==0.57.0"]
# ///
"""A browser sends a request to a server (introduction/http_fundamentals.rst).

Run: uv run _images/sources/http/xkcd-request.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(next(p for p in Path(__file__).resolve().parents if (p / 'toolkit.py').exists())))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from toolkit import *  # noqa: E402,F403
from _xkcd import draw  # noqa: E402

save(
    draw(with_response=False),
    'A browser sends a request to the xkcd server',
    'A sequence diagram where the browser sends the message "Hey! Can I see today\'s comic?" to the xkcd server.',
)
