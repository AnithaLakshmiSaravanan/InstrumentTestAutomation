#!/usr/bin/env bash

# Don't auto-fail if no relevant files are found
set +e

# We look for all files changed that end in .py , but exclude the reference test files some of which are deliberately broken
# We use the three dots "..." in the diff to show changes only from our branch, not including those that went into the base branch
git diff --name-only "origin/${CHANGE_TARGET}"..."origin/${CHANGE_BRANCH}" | grep -vE '^ci/pylint/tests/' | grep -E '.py$' > "${TEMP_FILE_NAME}.all"

count_files() {
    grep -Ec '$' "${TEMP_FILE_NAME}.$1" > "${TEMP_FILE_NAME}.$1.count"
}

# Python2 files need to declare themselves with a shebang line
# Any python file with a python2 declaration is python2
#  and by default all others are considered python3

grep -lP  '^#!.+python2$' $(xargs echo < "${TEMP_FILE_NAME}.all") > "${TEMP_FILE_NAME}.p2files"
grep -lvP '^#!.+python2$' $(xargs echo < "${TEMP_FILE_NAME}.all") > "${TEMP_FILE_NAME}.p3files"

count_files p2files
count_files p3files

for f in "${TEMP_FILE_NAME}".p?files; do
    echo "$f :"
    cat "$f"
done
