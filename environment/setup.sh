#!/bin/bash
# Install Python packages into the container overlay.
#
# All pip installs go here, NOT in container.def.
# Use uv pip install --system for speed.
#
# This paper's dependencies:
# - OmniSTEval (already cloned in method/OmniSTEval)
# - mosestokenizer, PyYAML, sacrebleu (OmniSTEval requirements)

set -e

# Install packages using uv (pre-installed, faster)
uv pip install --system \
    mosestokenizer>=1.2.1 \
    PyYAML>=6.0.3 \
    sacrebleu>=2.5.1

# Install OmniSTEval from the cloned repository
if [ -d "/home/user/method/OmniSTEval" ]; then
    uv pip install --system -e /home/user/method/OmniSTEval
fi
