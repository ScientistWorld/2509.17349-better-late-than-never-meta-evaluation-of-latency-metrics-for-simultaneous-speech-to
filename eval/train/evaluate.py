#!/usr/bin/env python3
"""Compatibility scorer for the visible split.

The active gym uses the shared benchmark artifacts. This module intentionally
delegates to eval.evaluate without invoking method code.
"""

from __future__ import annotations

import sys

from eval.evaluate import main


if __name__ == "__main__":
    if len(sys.argv) == 1:
        sys.argv.append("scoring/scores_train.json")
    if "--slice" not in sys.argv:
        sys.argv.extend(["--slice", "train"])
    main()
