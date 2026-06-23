#!/usr/bin/env bash

# Basic help:
# Run this script from within the root of the repo
#
# export PYTHONPATH=$WORKSPACE
# bash ci_scripts/run_nosetests.sh tests_inr_api/
#
# Extended help: see bottom of file


# Bash Unofficial Safe-Mode
# -x : echo commands
# -e : fail on non-zero exit status
# -u : if variable is not set, it is an error (fail fast)
# -o pipefail : if a component of a pipe fails, whole pipe fails
set -xeuo pipefail

export PYTHONUTF8=true

DIAGNOSTIC_FILE_PATTERNS=(
    # this is an array
    # put each element between quotes, separated by whitespace (spaces, newline)
    "*spdg.csv"
    "spdg*.csv"
    "*spdg.png"
    "spdg*.png"
    "saved*"
)

# If variable is set, use its own value, otherwise use the value after ':-'
# "${VARNAME:-alternative content}"
# Allows overriding with a custom results file name
LDX_TEST_XML_FILE="${LDX_TEST_XML_FILE:-results_${BUILD_TAG}.xml}"


main() {
    # Print help if requested. See help text at bottom of file.
    if [[ "$*" =~ --help ]]; then printhelp; exit; fi

    # ---

    print_useful_info

    # Get current working directory, to return to it later
    local working_dir="$(pwd)"

    cd "$WORKSPACE"

    # Install requirements.txt for specified files
    bash "${WORKSPACE}/ci_scripts/prepare-python-libs.sh" "$@"

    # Global clean
    git clean -dfx

    cd "$working_dir"

    # Run nosetests ; if non-zero status, retain it, and continue to log collection etc.
    # We pass "$@", that is, all the options passed to main() , which should be all
    #  the options passed to the script, which should be just bare nosetest arguments.
    res=0
    nosetests -q -s --with-xunit --xunit-file="${WORKSPACE}/${LDX_TEST_XML_FILE}" --logging-level=DEBUG "$@" || res="$?"

    # The logging framework tries to create the ./logs/ folder in the parent folder if the parent folder
    #  also contains a folder called "framework" - typically, the Jenkins workspace
    cd "$WORKSPACE"

    # "${var[@]}" <-- (with quotes) expand as an array (and preserve whitespaces inside array elements)
    collect_files_by_pattern "${DIAGNOSTIC_FILE_PATTERNS[@]}"

    # We need to create the zipfile outside of the ./logs/ directory, otherwise it will
    #  try to add itself
    zipfile_path="./${BUILD_TAG}_logs.zip"
    python -m zipfile -c "$zipfile_path" "./logs/"
    mv "$zipfile_path" "./logs/"

    # Return the exit status of the nosetests run
    return $res
}

print_useful_info() {
    cat /etc/os-release
    cat /opt/uut_config.ini
    ls /dev/ldx_* || true # don't fail if not found
}

collect_files_by_pattern() {
    for pat in "$@"; do
        # Find files by this pattern's name, copy it to
        #  logs/ folder, preserving the path nesting (by using rsync -R option)
        #  to prevent same-name files from otherwise overwriting eachother
        # Exclude finding files in ./logs itself, to prevent nested duplication
        find . -name "$pat" -not -path "./logs/*" -exec rsync -avR "{}" ./logs/ ";"
    done
}

printhelp() {
    # multi-line string
    cat <<'EOHELP'
A script to run nosetests whilst also gathering logs etc.

This is to replace the bash snippets that are copy-pasted around various jobs. (noted as of 2021-07-*)
Call this script on one line with the appropriate arguments, rather than copying the same script unmaintainably around.

The script takes care of

* Creating a results XML file
* Setting basic nosetests options
* Collecting diagnostic data files
* Creating a ZIP file in ${WORKSPACE}/logs/


Basic usage:

    bash run_nosetests.sh NOSETEST_ARGS ...


In a Jenkins build step, simply call this script with any nosetest arguments.

For example:

    export PYTHONPATH="$WORKSPACE"

    # Example: pass a file and a folder to nosetests

    bash ci_scripts/run_nosetests.sh tests_basic/test_basic.py tests_inr


    # Example: pass "ignore" options to nosetests

    bash ci_scripts/run_nosetests.sh tests_basic --ignore-files test_edge_detect.py


    # Example: switch to a folder, and run nosetests

    cd tests_basic
    bash ../ci_scripts/run_nosetests.sh


Environment Variables

    LDX_TEST_XML_FILE : create a xUnit result file using this name, instead of automatically determinig the file name.

        export LDX_TEST_XML_FILE=results_setup_and_basic.xml
        bash ci_scripts/run_nosetests.sh tests_setup/ tests_basic/

EOHELP
    # EOHELP, the string terminator defined at top of string, must be on its own line, with no leading or trailing whitespace
}

# Call the main() function, passing in the script's arguments directly
main "$@"
