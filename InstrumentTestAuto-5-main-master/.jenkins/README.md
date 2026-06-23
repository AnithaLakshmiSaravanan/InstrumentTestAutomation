# Instrument Software Test PR Pipeline

This Jenkins pipeline is designed to automate the process of building, testing, and merging pull requests.

## How To Use

The PR pipeline is activated when a PR is raised. The pipeline will shows as a "Checks" job within the github PR view. All PR updates (open and pushes to the branch) will result in the pipeline activating. This will fail with the message: "Thie job was not triggered by a PR Approval". Once an approval has been added then the pipeline will run the full suit of builds and tests. During the pipeline run time additional comments will be posted to the PR to indicate activty, success or failure.

Below is a summary of the pipeline stages, actions, and events:

## Parameters

- **APPROVAL_CHANGE**: A string parameter to indicate if the job was triggered by a PR approval (default: 'false').
- **INSTRUMENT_VERSION**: A string parameter to specify the instrument version (default: 'dev').

## Environment Variables

- **IARBUILD_PATH**: Path to the IAR build executable.
- **EWP_STM32F7XXLIB_PATH**: Path to the STM32F7XX library project file.
- **FIRMWARE_NAME**: Name of the firmware.
- **NUM_CORES**: Number of cores to use for parallel builds.
- **EWP_CRYPTOAUTHLIB_PATH**: Path to the CryptoAuthLib project file.
- **EWP_TX_PATH**: Path to the TX library project file.
- **EWP_GX_PATH**: Path to the GX library project file.
- **EWP_FX_PATH**: Path to the FX library project file.
- **EWP_UX_PATH**: Path to the UX library project file.
- **EWP_UX_FTDI_PATH**: Path to the UX FTDI library project file.
- **EWP_POCIFIRMWARE_PATH**: Path to the POCI firmware project file.
- **TARGET_PLATFORM_ARGVARS**: Target platform argument variables.
- **TOOLS_IAR**: Path to the IAR tools.
- **AWS_S3_BUCKET**: S3 bucket for storing artifacts.
- **GIT_REPO**: Git repository URL.

## Stages

### 1. Prebuild

- **Options**: `skipDefaultCheckout true`
- **Steps**:
  - Check if the job was triggered by a PR approval.
  - Set environment variables for AWS full path and artifact URL.
  - Print PR details and environment variables.

### 2. Github PR Checks

- **Agent**: `Codebuild`
- **Options**: `skipDefaultCheckout true`
- **Steps**:
  - Run AWS CodeBuild with the `pr.yml` build specification.
    - Checks for "Request for Changes" and fails if there is an outstanding request for change.
    - Checks for at least 1 approval.
    - Publishes a comment to the github PR to detail the active jenkins run.

### 3. Build Instrument Software - Debug Firmware

- **Agent**: `Build_Slave`
- **Environment**:
  - `LIB_MODE`: 'Debug'
  - `IMG_MODE`: 'Debug'
  - `OUT_FOLDER`: 'Debug'
- **Options**: `skipDefaultCheckout true`
- **Steps**:
  - Clean workspace.
  - Checkout the source code.
  - Build various libraries and firmware using IAR build tool.
  - Upload build artifacts to AWS S3.
- **Post Actions**:
  - On failure, run AWS CodeBuild with the `prfailure.yml` build specification.

### 4. Test

- **Parallel Stages**:
  - **Scripted Test Stage**:
    - **Agent**: `full_ci_rig`
    - **Options**: `skipDefaultCheckout true`
    - **Steps**:
      - Define and run parallel test stages for various test suites.
      - Each test stage includes:
        - Flashing the rig.
        - Running basic tests.
        - Running specific tests.
        - Archiving artifacts and uploading logs to AWS S3.
      - On failure, run AWS CodeBuild with the `prfailure.yml` build specification.

### 5. Test Result Publish Failure

- **Agent**: `Codebuild`
- **Options**: `skipDefaultCheckout true`
- **When**: `currentBuild.result != 'SUCCESS'`
- **Steps**:
  - Run AWS CodeBuild with the `prfailure.yml` build specification to publish test results.

### 6. Merge PR

- **Agent**: `Codebuild`
- **Options**: `skipDefaultCheckout true`
- **When**: `currentBuild.result == 'SUCCESS'`
- **Steps**:
  - Run AWS CodeBuild with the `prmerge.yml` build specification to merge the PR.
    - Checks for "Request for Changes" and fails if there is an outstanding request for change.
    - Checks for at least 1 approval.
    - Approves the PR
    - Merges the PR
    - Publishes a comment to the github PR to detail the complete jenkins run.

### 7. Complete

- **Agent**: `none`
- **Options**: `skipDefaultCheckout true`
- **Steps**:
  - Print a completion message.

## Summary

This pipeline automates the process of building and testing the latest Instrument firmware with the current PR. It includes stages for prebuild checks, building the firmware, running tests, publishing test results, and merging the PR if all tests pass. The pipeline uses AWS CodeBuild for various build and test steps and uploads artifacts and logs to AWS S3.
