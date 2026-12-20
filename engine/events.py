import json
import logging
import time


def event(name, start=None, **fields):
    """Callers supply counts, flags and exception types only."""
    if start is not None:
        fields["ms"] = round((time.monotonic() - start) * 1000, 1)
    logging.getLogger("amrit").info(json.dumps(dict(event=name, **fields)))
