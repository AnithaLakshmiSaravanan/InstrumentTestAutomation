# Jenkins uses 'sh' shell by default ; this makes scripting harder.
# All the Linuxes we use have 'bash' shell, use that instead.
if [ "$ISBASH" != true ]; then ISBASH=true exec bash "$0" "$@"; fi

# ~ Now we know we are in bash, add safe mode
# Safety first! Always at top of bash scripts
set -euo pipefail

# In your Jenkins job, you must create a CI_SPECIFIC_TESTS parameter
#   in which the user must specify a list of file paths inlcuding
#   their test folder.

require_var() {
    local label="$1"
    local content="$2"

    if [[ -z "$content" ]]; then
        echo "ERROR: '\$$label' not set. Aborting."
        exit 10
    fi
}
check_arguments() {
    if [[ -z "${CI_SPECIFIC_TESTS:-}" ]]; then
        echo "No specific test files supplied in \$CI_SPECIFIC_TESTS"
        echo
        echo 'Example:'
        echo '  CI_SPECIFIC_TESTS="tests_covid_anti/test_COVID_anti_nasal.py tests_inr/test_INR_plasma.py tests_ddimer "'
        exit 10
    fi

    require_var WORKSPACE "${WORKSPACE:-}"
    require_var BUILD_TAG "${BUILD_TAG:-}"

}

main() {
    local testitem
    local ci_test_folder
    local ci_test

    check_arguments
    export PYTHONPATH="$WORKSPACE:${PYTHONPATH:-}"

    rm -rf "$WORKSPACE/logs" || echo "Logs folder did not exist."
    mkdir -p "$WORKSPACE/logs"

    exit_code=0

    for testitem in "$@"; do
        echo "Running specified test: '$testitem'"

        if [[ "$testitem" =~ / ]] && [[ ! "$testitem" =~ /$ ]]; then
            echo "--> file specified"
            ci_test_folder="$(dirname "$testitem")"
            ci_test="$(basename "$testitem")"
        else
            echo "--> folder specified"
            # Use basename in case there's a trailing '/'
            ci_test_folder="$(basename "$testitem")"
            ci_test=""
        fi

        local test_dir="$WORKSPACE/$ci_test_folder"
        if [[ ! -d "$test_dir" ]]; then
            echo "ERROR: Could not find <$test_dir>"
            exit_code=1
            continue
        fi

        cd "$WORKSPACE/$ci_test_folder"
        ci_test_name="$ci_test"
        if [[ -z "$ci_test_name" ]]; then
            ci_test_name="$ci_test_folder"
        fi

        # We do not quote $ci_test below
        # This allows it to disappear as an argument rather than an explicit empty-string argument.
        nosetests -q -s $ci_test --with-xunit --xunit-file="$WORKSPACE/results_${ci_test_name}.xml" --logging-level=DEBUG || exit_code=1
    done

    gather_logs "$exit_code"
}

gather_logs() {
    local exit_code="$1"; shift
    echo "Gathering logs and exiting with [$exit_code]"

    inr_dir="$WORKSPACE/tests_inr" # From INR Calculations, if ran

    if [[ -f "$inr_dir/spdg.csv" ]]; then
        echo "File spdg.csv exists."

        cd "$WORKSPACE/tests_inr"
        tar cvzf "$WORKSPACE/logs/${BUILD_TAG}_spdg.zip" spdg.csv
    fi
    
    cd "$WORKSPACE/logs"
    tar cvzf "${BUILD_TAG}_logs.tgz" *.log

    exit "$exit_code"
}

# Do not quote, let the string split along spaces
main $CI_SPECIFIC_TESTS
