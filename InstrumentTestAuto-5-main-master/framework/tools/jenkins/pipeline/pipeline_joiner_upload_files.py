"""
Upload a number of items to Github using the github_pull_request_if.py script

You must supply two environment variables:

- GITHUB_API_TOKEN    : The Personal Access Token for accessing Github
- RELEASE_TAG         : The git tag against which to upload

You can specify an optional environment variable:

- ASSET_REPO          : An alternative repository (for testing purposes) supplied as a `name/repo` string

Arguments to this script are the files, or globs, to upload.

e.g.
    set GITHUB_API_TOKEN=a6f56fge32befc
    set RELEASE_TAG=v2.0.3_rc1
    github_pull_request_if.py "%BUILD_TAG%_logs.zip" "*.hex" "*.map"

"""

from __future__ import absolute_import
import subprocess
import os
import sys

import pipeline_utils as utils
import fcilog

COMMAND_BASE = None

def main():

    load_command()

    all_res = 0
    targets = sys.argv[1:]

    fcilog.info("Uploading {targets}".format(targets=targets))

    for target in targets:
        target_command = upload_command_for(target)
        res = run_command(target_command)
        if res > 0:
            all_res = 1

    if all_res > 0:
        fcilog.error("ERROR: Some items failed to copy out.")

    exit(all_res)


def load_command():
    global COMMAND_BASE
    global GITHUB_API_TOKEN

    # Fails if any of the named environment variables are not present
    config = utils.getEachEnviron([
        'GITHUB_API_TOKEN',
        'RELEASE_TAG',
        ], require=True)

    GITHUB_API_TOKEN = config['GITHUB_API_TOKEN']

    # Environment variable ASSET_REPO is optional
    asset_repo = os.getenv('ASSET_REPO')
    if asset_repo:
        asset_repo = ["--asset_repo", asset_repo]
    else:
        asset_repo = []

    script_path = os.path.sep.join(["framework", "tools", "jenkins", "github", "github_pull_request_if.py"])

    COMMAND_BASE = ["python", script_path, "-b", "dev", "-a", "publish_asset", "--release_tag", config['RELEASE_TAG']] + asset_repo


def run_command(target_command):
    fcilog.debug(" ".join(target_command) )
    target_command_with_token = target_command + [GITHUB_API_TOKEN]
    res = subprocess.call(target_command_with_token)

    if res > 0:
        fcilog.error("ERROR: copy failed for {command}".format(command=target_command) )

    return res


def upload_command_for(target):
    new_command = COMMAND_BASE[:]
    new_command.extend(["--upload_path", target])
    return new_command


if __name__ == "__main__":
    main()
