# PyLint Checker

This folder, and the `ci/pylint.Jenkinsfile` pipeline, is designed to kick in automatically upon PR creation, and on PR update, to check any python files that have changed in the PR.

It functions as such:

* `get_changes.sh` will check the files changed between the PR and the target branch and identify any python files, as well as separate them into Python 2 and Python3 files
    * these will be written to temp files in `/tmp`
    * these will ignore the files in `pylint/tests` since some of those files are deliberately broken to sanity-check the negative test case of this pipeline
* `setup_virtualenv.sh` will ensure two virtual environments, one for Python 2 and one for Python 3, since each needs a different version of the same command `pylint`
* `test_pylint_ci.sh` will run if any changes to `ci/pylint` were detected
* `run_pylint.sh` will run against the changed file and report any errors. Warnings are ignored.
