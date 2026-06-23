pipeline {
    parameters {
        string(defaultValue: 'v5/main', name: 'AUTOMATION_GIT_TAG', trim: true)
        booleanParam(name: 'UNDER_DEVELOPMENT', defaultValue: false, description: 'Are we running this as a test or not?')
        string(defaultValue: '', name: 'release_to_ensure', trim: true, description: 'S3 path or git release for the firmware build to be flashed (blank for none)')
        string(defaultValue: 'full_ci_rig', name: 'RIGS_TO_USE', trim: true)
    }

    environment {
        AWS_FOLDER = "Roche-Lumira/instrument-firmware/test_pr_pipe"
        AWS_S3_BUCKET = "s3://ldx-artifact-store/${AWS_FOLDER}"
        GIT_REPO = "github.com/Roche-Lumira/InstrumentTestAuto"
    }

    agent none

    options {
        copyArtifactPermission('*');
        disableConcurrentBuilds(abortPrevious: !params.UNDER_DEVELOPMENT)
    }

    stages {
        stage('Test') {
            agent { label 'Codebuild' }
            steps {
                script {
                    def parallelStages = [:]

                    def listTests = [
                        [name: 'Passwords Tests', folder: 'tests_password', testFiles: 'test_autologin_audit.py test_change_pwd.py test_critical_lcf.py'],
                        [name: 'Basic Tests', folder: 'tests_basic'],
                        [name: 'Units of Measure Tests', folder: 'tests_units_of_measurement', testFiles: 'test_uom_compatible_installation.py test_uom_incompatible_load_during_test.py']
                    ]

                    for (test in listTests) {
                        def testName = test.name
                        def testFolder = test.folder
                        def testFiles = test.get('testFiles', '')

                        parallelStages["${testName}"] = {
                            node(params.RIGS_TO_USE) {
                                withEnv([
                                    "BUILD_TAG=Flash",
                                    "PYTHONPATH=$WORKSPACE",
                                    "ALLOW_LISTED_ERRORS=GUI update failure,In usbRegisterClasses line,ERROR_FILE_DELETE_FAIL,I2C2 ERROR Address A2,BAD FITLINXX FW VERSION",
                                    "ALLOW_LISTED_WARNINGS=Background Scanning disabled,RX event during transmission,Touchscreen resolution check failed,Expected fitlinxx FW,Unexpected NFC FW version,SYSTEM POWERING OFF NOW",
                                    "PYTHON_BINARY=python3",
                                ]) {
                                    try {
                                        stage("Setup ${testName}") {
                                            cleanWs()
                                            checkout([$class: 'GitSCM',
                                                        branches: [[name: params.AUTOMATION_GIT_TAG]],
                                                        extensions: [[$class: 'WipeWorkspace']],
                                                        userRemoteConfigs: [[credentialsId: 'Lumira-Jenkins', url: 'https://github.com/Roche-Lumira/InstrumentTestAuto.git']]
                                            ])
                                            sh "${PYTHON_BINARY} -m pip install -r requirements.txt"
                                        }
                                        stage("Run ${testName}") {
                                            // Renamed mapping here
                                            def releaseToEnsure = params.release_to_ensure ?: ""
                                            def results_file = "results_${testName.replaceAll(' ', '_')}.xml"

                                            sh """
                                                export RESULTS="$WORKSPACE/${results_file}.xml"
                                                export TEST_PATH="${testFiles}"
                                                export TEST_FOLDER="${testFolder}"
                                                export RELEASE_TO_ENSURE=${releaseToEnsure}
                                                ${PYTHON_BINARY} ci_scripts/flash_if_needed_and_run_test.py
                                                if [ -d "logs" ]; then
                                                    cd logs && tar cvzf ../${testName.replaceAll(' ', '_')}_logs.zip *.log || true
                                                fi
                                            """
                                            junit "results_${results_file}.xml"
                                        }
                                    } catch (Exception e) {
                                        echo "Error in ${testName}: ${e}"
                                        currentBuild.result = 'FAILURE'
                                    } finally {
                                        archiveArtifacts artifacts: "${results_file}, *_logs.zip", allowEmptyArchive: true
                                    }
                                }
                            }
                        }
                    }
                    parallel parallelStages
                }
            }
        }
    }
}
