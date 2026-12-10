"""stderr logging setup; stdout stays clean for CLI tables and machine output."""

from __future__ import annotations

import logging


def configure_logging(*, trace: bool = False) -> None:
    root = logging.getLogger("ad_banner")
    root.setLevel(logging.DEBUG if trace else logging.INFO)
    if not root.handlers:
        stream = logging.StreamHandler()
        stream.setFormatter(logging.Formatter("%(levelname)s %(name)s: %(message)s"))
        root.addHandler(stream)
    for handler in root.handlers:
        handler.setLevel(logging.DEBUG if trace else logging.INFO)
    root.propagate = False
