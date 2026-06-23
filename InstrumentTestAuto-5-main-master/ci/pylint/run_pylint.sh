set -x

. "$(dirname "$0")/venv_names.sh"

set -euo pipefail

# VENV_DIR is the virtual environment in which pylint was installed
#  see setup_virtualenv.sh and pylint.Jenkinsfile
# VENV_NAME allows the selection to be controlled from pipeline calls
#  which may not have access to some system variables
VENV_NAME="$1"; shift

case "$VENV_NAME" in
py2)
    VENV_DIR="$PY2_VENV" ;;
py3)
    VENV_DIR="$PY3_VENV" ;;
*)
    echo "Not a valid venv name (py2|py3) : $VENV_NAME"
esac

# TEMPFILE is like "change_name-job_name.py2files"
#  It is a file listing every python file to check, one file per line
TEMPFILE="$1"; shift


cd "$WORKSPACE"

if [[ "$(grep -Ec '$' "$TEMPFILE")" -gt 0 ]]; then
    set +xeu # Turn off auto-fail during venv load
    source "$VENV_DIR/bin/activate"
    set -xeu # ... and turn it back on

    # Running pylint with -E flag only fails if actual errors were encountered
    # xargs runs the arguments as a command, and appends all lines of stdin to the command
    xargs pylint -E < "$TEMPFILE"
fi
