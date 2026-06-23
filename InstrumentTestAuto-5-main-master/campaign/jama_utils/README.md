# Campaign Runner

## Purpose

Campaign Runner is a tool to execute a collection of tests and store results in JAMA. Campari is the 
CAMpaign PArallel Runner (Instrument). This is the new home of Campari.

The CSV defining the campaign (example in "campaign.csv") defines meta-information associated with the test folder,
as well as the relevant JAMA tags/IDs associated with the defined test.

The code here is in python3

### Manifest

`jama_campari.py` is run by the jenkinsfile (see framework/ci/campari/Jenkinsfile) with the -l option to generate a
JSON list of all the tests to run as part of the campaign. It is then run with -r option on each rig used within the campaign to
execute the specific test run, and to store the result back in jama.

`jamarest.py` is an interface to the JAMA REST API

`campaign_runner.py` is called by jama_campari to do the actual running of each individual test

`requirements.txt` is the python3 requirements for this folder of scripts (not repo root)

### Note

This has only been fully tested for nose/pytest tests and not other kinds. The code for other test types may well
still work, but has not been verified.

For extended history, see also the jama_utils folder in ldx2_system_tools, now deprecated.

Historically, this repo used to be called freyaCI and the software repo freya, in case references to these are seen.
