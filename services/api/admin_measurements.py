"""Coalesce identical editorial audits; never cache live sales or permissions."""
from copy import deepcopy
from threading import Lock
from time import monotonic

TTL = 60
_lock = Lock()
_results = {}


def measure(name, calculate):
    # Several admin panels request the same CPU-heavy samples together. Only
    # one audit runs per key; failures are not cached and auth stays upstream.
    with _lock:
        hit = _results.get(name)
        if hit and monotonic() < hit[0]:
            return deepcopy(hit[1])
        result = calculate()
        _results[name] = (monotonic() + TTL, deepcopy(result))
        return result
