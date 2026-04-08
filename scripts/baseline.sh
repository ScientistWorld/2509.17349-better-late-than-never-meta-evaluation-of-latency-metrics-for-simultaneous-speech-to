#!/bin/bash
# Baseline metrics are computed inside the standard evaluation. This script
# exists so future agents can rerun the same benchmark and inspect baseline
# accuracies against exact true latency.

set -euo pipefail

cd /home/user

bash scripts/evaluate.sh
