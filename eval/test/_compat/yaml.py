"""Minimal PyYAML compatibility shim for latency-only short-form scoring."""

import json


class CLoader:
    pass


def load(handle, Loader=None):
    text = handle.read()
    return json.loads(text)
