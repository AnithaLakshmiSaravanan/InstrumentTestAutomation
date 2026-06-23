# Campaign Runner

## Note

Moved to $REPO/campaign

## Purpose

Campaign Runner is a tool to execute a collection of tests and store results in JAMA. Campari is the 
CAMpaign PArallel Runner (Instrument). The old campaign runner is now deprecated.

The CSV defining the campaign (example in "campaign.csv") defines meta-information associated with the test folder,
as well as the relevant JAMA tags/IDs associated with the defined test.

## Deployment notes

### `plugins/rednose.py`

A submodule of `nosetest`, called `rednose`, can be made to report a verdict for each test as it finishes, rather than the default behaviour of nosetest only reporting an overall result at the end of the run.

However, the verdict as printed by rednose is a single word, which is common enough to appear in the console output log.
A special version of the file currently resides in `plugins/rednose.py`, which modifies the verdict string to explicitly state the string `Verdict: ` with "PASS", "FAIL" or "ERROR". This is checked for during the runtime, so that the counter for the test summary can be updated.
Currently, deployment for a CI Rig requires this copy of rednose.py to replace the one embedded in the library's install path. **This is not a practice to repeat**. Currently to achieve the functionality desired, we still require it. TODO / we will need to see if there is a way to not requiring overwriting a file in a managed plugin location, either by pull-requesting the change to the Rednose project itself, or by finding a different way of obtaining the granular information - either a more extensive parse of the output to identify a rednose result string, or possibly parsing the xUnit result XML after run execution, and converting this to the test result CSV format we currently output.

This will no longer be used when we switch over to pytest/python3
