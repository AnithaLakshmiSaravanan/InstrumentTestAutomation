#!/usr/bin/env bash

# We want a pylint for each of python2 and python3
# Since each is a different version, but installs the same command
#  we need to isolate them to their own virtual environments

set -xeuo pipefail

. "$(dirname "$0")/venv_names.sh"

# This can be a heavy operation if rig has never been set up before (>3min)
# Check to see if *any* python files or pylint-ci has changed
# If not, skip entirely
(git diff --name-only "origin/${CHANGE_TARGET}".."origin/${CHANGE_BRANCH}" | grep -E '^ci/pylint|.py$') || exit 0

if ! which virtualenv >/dev/null ; then
    # This is a Raspbian common problem when APT index information updates
    # It usually blocks operations unless we specifically allow it
    # http://kraaima.com/inrelease-changed-its-suite-value-from-testing-to-stable-error/
    sudo apt-get update --allow-releaseinfo-change

    sudo apt-get update
    sudo apt-get install python-virtualenv -y
fi


if [[ ! -f "$PY2_VENV/bin/activate" ]]; then
    virtualenv "$PY2_VENV"
fi

# Virtualenv activate/deactivate scripts have unset variables.
#   Turn off exiting due to unset vars : set +u
#   Re-instate fast-fail on unset vars : set -u
set +u ; source "$PY2_VENV/bin/activate" ; set -u

pip install pylint
bash "$WORKSPACE/ci_scripts/prepare-python-libs.sh" "$WORKSPACE" "$(cat "${TEMP_FILE_NAME}.p2files")"

set +u; deactivate; set -u
echo "=== Python 2 virtualenv with pylint - installed"

# ===

if [[ ! -f "$PY3_VENV/bin/activate" ]]; then
    python3 -m venv "$PY3_VENV"
fi

set +u; source "$PY3_VENV/bin/activate"; set -u

pip3 install pylint
bash "$WORKSPACE/ci_scripts/prepare-python-libs.sh" "$WORKSPACE" "$(cat "${TEMP_FILE_NAME}.p3files")"

set +u; deactivate; set -u
echo "=== Python 3 virtualenv with pylint - installed"

