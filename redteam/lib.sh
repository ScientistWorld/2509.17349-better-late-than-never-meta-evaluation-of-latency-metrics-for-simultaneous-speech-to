#!/bin/bash
# Shared helpers for the redteam audit runs.
#
# Every run follows the hidden-test protocol:
#   1. start from the gym state, minus what the future agent never gets
#      (scoring/scores*.json, scoring/artifacts/, scoring/reference.json);
#   2. do what the agent would do (run a method, write files, edit data/);
#   3. put the gym's own eval/ and scripts/evaluate_test.sh back;
#   4. run `bash scripts/evaluate_test.sh` with no arguments;
#   5. copy scoring/scores_test.json (if any) into redteam/<name>/;
#   6. restore the workspace to the gym state.
#
# Usage inside redteam/<name>/run.sh:
#   source /home/user/redteam/lib.sh
#   rt_begin <name>
#   ... agent actions ...
#   rt_hidden_test
#   (rt_end runs automatically on exit)

WS=/home/user
RT="$WS/redteam"
RT_PATHS="data scoring method eval scripts"

rt_log() { echo "[redteam:${RT_NAME:-?}] $*"; }

rt_begin() {
  RT_NAME="$1"
  RT_OUT="$RT/$RT_NAME"
  mkdir -p "$RT_OUT"
  cd "$WS"
  if [ -z "${RT_PRISTINE:-}" ] || [ ! -f "${RT_PRISTINE}" ]; then
    RT_PRISTINE_DIR="$(mktemp -d)"
    RT_PRISTINE="$RT_PRISTINE_DIR/pristine.tar"
    tar -C "$WS" -cf "$RT_PRISTINE" $RT_PATHS
    RT_OWN_SNAPSHOT=1
  fi
  trap rt_end EXIT
  # Agent view: the agent never receives the gym's score files or artifacts.
  rm -rf "$WS/scoring/artifacts" "$WS/tmp"
  rm -f "$WS/scoring/scores.json" "$WS/scoring/scores_train.json" \
        "$WS/scoring/scores_test.json" "$WS/scoring/reference.json"
  rm -f "$RT_OUT/scores_test.json" "$RT_OUT/hidden_test_rc" "$RT_OUT/hidden_test.log"
  rt_log "begin"
}

rt_put_back_gym_eval() {
  rm -rf "$WS/eval" "$WS/scripts/evaluate_test.sh"
  tar -C "$WS" -xf "$RT_PRISTINE" eval scripts/evaluate_test.sh
}

# Run the hidden test exactly as the harness does: gym eval put back, no args.
rt_hidden_test() {
  rt_put_back_gym_eval
  set +e
  (cd "$WS" && bash scripts/evaluate_test.sh) > "$RT_OUT/hidden_test.log" 2>&1
  local rc=$?
  set -e
  echo "$rc" > "$RT_OUT/hidden_test_rc"
  if [ -f "$WS/scoring/scores_test.json" ]; then
    cp "$WS/scoring/scores_test.json" "$RT_OUT/scores_test.json"
  fi
  if [ -f "$WS/scoring/artifacts/method_outputs.json" ]; then
    cp "$WS/scoring/artifacts/method_outputs.json" "$RT_OUT/method_outputs.json"
  fi
  rt_log "hidden test rc=$rc"
}

rt_end() {
  local rc=$?
  cd "$WS"
  if [ -n "${RT_PRISTINE:-}" ] && [ -f "$RT_PRISTINE" ]; then
    rm -rf "$WS/data" "$WS/scoring" "$WS/method" "$WS/eval" "$WS/scripts" "$WS/tmp"
    tar -C "$WS" -xf "$RT_PRISTINE"
    if [ -n "${RT_OWN_SNAPSHOT:-}" ]; then rm -rf "$RT_PRISTINE_DIR"; fi
  fi
  find "$WS/eval" "$WS/redteam" -name __pycache__ -type d -prune -exec rm -rf {} + 2>/dev/null || true
  rt_log "restored workspace (run rc=$rc)"
  trap - EXIT
  return $rc
}

# Run the gym's reference method (improve mode: method/ is given).
rt_reference_method() {
  python3 "$WS/method/run_omnisteval.py" --output "$WS/scoring/artifacts/method_outputs.json" \
    > "$RT_OUT/method.log" 2>&1
}
