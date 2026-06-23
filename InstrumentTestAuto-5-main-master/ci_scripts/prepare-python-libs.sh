#!/usr/bin/env bash

# This script allows individual test folders to specify their own requirements.txt file
# Add a requirements.txt file to your tests folder, to only install your requirement if your test were to run
# (reduces load on the global requirements.txt)

set -euo pipefail

echo "Ensuring pip dependencies"

main_locations=(:)

# No arguments specified to script,
#  install local requirements.txt as we assume
# we are in the folder in which we are about to run tests
if [[ -z "$*" ]]; then
    main_locations+=(./requirements.txt)
fi

# For each argument. We can take any nosetests args, including flags
#  as we check for directory existence prior to confirmation
for location in "$@"; do
    if [[ -f "$location" ]]; then
        location="$(dirname "$location")"
    fi

    # Remove trailing slashes to remove folder duplication "mydir/" vs "mydir//"
    location="$(echo "$location"|sed -r 's|/+$||')"

    # If req file exists, and has not already been registered
    if [[ -f "$location/requirements.txt" ]] && [[ ! "${main_locations[*]}" =~ "$location" ]]; then
        main_locations+=("$location/requirements.txt")
    fi
done

for location in "${main_locations[@]:1}"; do
    echo "Installing pip dependencies at $location ..."
    pip install -r "${location}"
done
