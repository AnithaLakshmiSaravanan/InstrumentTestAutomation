#!/usr/bin/env bash

set -euo pipefail

cd "$(dirname "$0")"

RES=0

bash ./setup_virtualenv.sh

# ====
check_files() {
    local pyver
    local test_script
    local change_file

    pyver="$1"; shift

    change_file="$(mktemp)"

    test_script="good-$pyver-script.py"
    echo "ci/pylint/tests/$test_script" > "$change_file"
    if ! bash "./run_pylint.sh" "$pyver" "$change_file"; then
        echo "[FAIL] Check '$test_script' should have passed, but failed"
        RES=1
    else
        echo "[PASS] Check '$test_script' passed as expected"
    fi

    test_script="bad-$pyver-script.py"
    echo "ci/pylint/tests/$test_script" > "$change_file"
    if bash "./run_pylint.sh" "$pyver" "$change_file"; then
        echo "[FAIL] Check '$test_script' should have failed, but passed"
        RES=1
    else
        echo "[PASS] Check '$test_script' failed as expected"
    fi
}

# ====

check_files py2
check_files py3

exit $RES
