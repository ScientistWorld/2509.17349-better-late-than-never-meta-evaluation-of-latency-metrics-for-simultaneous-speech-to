#!/bin/bash
# Download all data and models needed for this environment.
#
# Estimated total download size: < 100 MB
# Estimated disk usage: < 200 MB
#
# This paper uses the OmniSTEval toolkit (https://github.com/pe-trik/OmniSTEval)
# which has already been cloned into method/. The toolkit uses:
# - mosestokenizer, PyYAML, sacrebleu (Python packages)
# - No pretrained models needed
# - No external datasets (we use synthetic data)
#
# All remaining dependencies are installed via setup.sh (pip install).

set -e

cd "$(dirname "$0")"

echo "=== Downloading dependencies ==="

# OmniSTEval is already cloned - install it
if [ -d "/home/user/method/OmniSTEval" ]; then
    echo "OmniSTEval found at /home/user/method/OmniSTEval"
    # Install OmniSTEval in editable mode
    uv pip install --system -e /home/user/method/OmniSTEval
    echo "OmniSTEval installed successfully"
fi

echo "=== Download complete ==="
echo "All dependencies are now available."
echo "Run 'bash scripts/method.sh' to generate synthetic data and evaluate metrics."
