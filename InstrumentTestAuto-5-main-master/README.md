# Instrument Software Automated Test for cobas lumira.

This repository stores the automated test environment, framework, and test cases for automated testing of the cobas lumira software.

## Repository Overview

- **framework/**: Core test framework and AWS utilities
- **tests_*/**: Test suites for various features and modules (e.g., COVID, CRP, INR, etc.)
- **ci_scripts/**: Scripts for CI/CD integration and automation
- **config/**, **calibration/**, **campaign/**: Configuration and calibration data
- **.github/**: GitHub Actions workflows
- **system_test_cypress_framework/**, **system_tests_cypress/**: Cypress-based system testing code

## Running tests on rigs
- The run_tests.yml workflow can be launched manually, where you specify the rig to run on, test path, branch of this repo to use and the release of firmware to install on the V5.
- The jama_campaign.yml workflow is given a Jama project, test plan and cycle and will run the tests in that cycle on the specified rigs in parallel.
- The calibration job can be used to calibrate a rig.

## Pull Request (PR) Workflows
- When a PR is approved, the ci_tests.yml workflow is triggered, which runs the test suite on the latest commit to the PR, using the latest dev version of instrument-firmware.

## Getting Started

1. Clone the repository and install dependencies from `requirements.txt`.
2. Review the test framework in `framework/` and the test suites in `tests_*/`.
3. Use the provided CI/CD scripts and buildspecs for automated testing and artifact management.

---
For more details, see the code and comments in each directory and buildspec file.

## Troubleshooting and Testing Aides

1. Screenshots. Sometimes when testing, you have done your navigation steps, but get unexpected results - perhaps there was an error in navigation, or perhaps screen transitions hadn't quite finished before the next step. This can allow you to snapshot the device under test. 

    - For debugging. Add a line (or several) at the point you need to verify, usually after navigation `self.screenshot_to_log(title="<filename, probably the screen name>")`, and run the test in Jenkins. It slows down the test, so use with care, and best to remove it after debugging unless needed for the test.
    - In the Jenkins logs will be an entry between `START SCREENSHOT` and `END SCREENSHOT` delimiters.
    - Copy the log including those delimiters and paste into a txt file
    - From your terminal, run `log_to_png.py` from the *project root*, and a screenshot will be generated and added to the project root
2. Local Testing. Running on Jenkins makes for a slow development cycle, so where possible, test locally in parallel, perhaps using teraterm to send commands
    - *Check the test APIs & docs* to see what's available
    - to test `self.get_pixels(x, y, x2, y2)` locally, use `DEV READ_FRAMEBUFFER x y x2 y2`
    - to test `self.po.result_history.result_detail.touch` navigation locally, use `GUI TOUCH x y`
        - the x, y coords locally should be the mid point of the rectangle defined in the `touch` command
