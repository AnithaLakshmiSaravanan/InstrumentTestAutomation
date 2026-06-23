#!/usr/bin/env python

from __future__ import absolute_import
import os

def main():
    log_folder = "logs"
    release_id = os.getenv("RELEASE_ID", "releaseID")

    os.chdir(log_folder)
    file_list = os.listdir(".")

    for fname in file_list:
        if "BUILD_DEBUG_FIRMWARE" in fname:
            os.rename(fname, "BuildLog_Debug_{}.txt".format(release_id))

        elif "BUILD_RELEASE_FIRMWARE" in fname:
            os.rename(fname, "BuildLog_Release_{}.txt".format(release_id))

        elif "BUILD_RELEASE_CI_FIRMWARE" in fname:
            os.rename(fname, "BuildLog_Release_CI_{}.txt".format(release_id))

        elif "RUN_CEEDLING_UNIT_TESTS" in fname:
            os.rename(fname, "UnitTestLog_{}.txt".format(release_id))


if __name__ == "__main__":
    main()

