#!/bin/bash
# Runtime Python dependencies are vendored in /home/user/pkgs so the
# reproduction does not rely on mutable system site-packages.

set -euo pipefail

echo "Using vendored Python packages from /home/user/pkgs; no pip installs required."
