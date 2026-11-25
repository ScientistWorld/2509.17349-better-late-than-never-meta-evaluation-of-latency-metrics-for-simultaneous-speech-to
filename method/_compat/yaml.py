"""Minimal YAML shim for OmniSTEval packaging.

Supports the simple list-of-dicts formats used by the bundled long-form
examples and by the workspace's synthetic segmentation files. Falls back to
JSON when possible.
"""

from __future__ import annotations

import json


class CLoader:
    pass


def _parse_scalar(value: str):
    value = value.strip()
    if not value or value in {"null", "Null", "NULL", "~"}:
        return None
    if (value.startswith('"') and value.endswith('"')) or (value.startswith("'") and value.endswith("'")):
        return value[1:-1]
    try:
        if any(token in value for token in (".", "e", "E")):
            return float(value)
        return int(value)
    except ValueError:
        return value


def _parse_inline_mapping(body: str) -> dict:
    mapping = {}
    for part in body.split(","):
        key, value = part.split(":", 1)
        mapping[key.strip()] = _parse_scalar(value)
    return mapping


def _parse_simple_yaml(text: str):
    items = []
    current = None
    for raw_line in text.splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#"):
            continue
        if line.startswith("- "):
            if current is not None:
                items.append(current)
            payload = line[2:].strip()
            if payload.startswith("{") and payload.endswith("}"):
                current = _parse_inline_mapping(payload[1:-1])
            else:
                current = {}
                if payload:
                    key, value = payload.split(":", 1)
                    current[key.strip()] = _parse_scalar(value)
        else:
            if current is None:
                raise ValueError("Unsupported YAML structure")
            key, value = line.split(":", 1)
            current[key.strip()] = _parse_scalar(value)
    if current is not None:
        items.append(current)
    return items


def load(handle, Loader=None):
    text = handle.read()
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        return _parse_simple_yaml(text)


safe_load = load
