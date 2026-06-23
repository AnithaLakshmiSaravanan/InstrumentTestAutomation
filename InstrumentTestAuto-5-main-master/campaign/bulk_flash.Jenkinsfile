library identifier: 'commonlib@dev',
    retriever: modernSCM([
      $class: 'GitSCMSource',
      credentialsId: 'Lumira-Jenkins',
      remote: 'https://github.com/Roche-Lumira/InstrumentTestAuto'
    ])
pipeline {
    agent any
    environment {
        CAMPATH = "campaign/jama_utils"
        GITHUB_OWNER = "Roche-Lumira"
        GITHUB_REPO = "instrument-firmware"
        PYTHON_BINARY = "python3"
        PYTHON_REQUIREMENTS = "requirements.txt"
        TEST_PATH = "tests_basic/test_door_functionality.py"
        FORCE_INSTALL = "true"
    }
    parameters {
        string(name: 'CI_RIGS', defaultValue: 'maxim-ci-e2-s031-hss maxim-ci-e2-s033-hss maxim-ci-e2-s008 maxim-ci-e2-s010 maxim-ci-e2-s011 maxim-ci-e2-s015 maxim-ci-e2-s019 maxim-ci-e2-s021 maxim-ci-e2-s022 maxim-ci-e2-s024 maxim-ci-e2-s025 maxim-ci-e2-s026 maxim-ci-e2-s028')
        string(name: 'USB_RIGS', defaultValue: 'maxim-dev-e2-s044 maxim-dev-e2-s014' )
        string(name: 'DEBUG_RIGS', defaultValue: 'maxim-dev-e2-s009' )
        string(name: 'TEST_BRANCH', defaultValue: 'v5/main')
        string(name: 'RELEASE_TO_ENSURE')
    }
    stages {
        stage('Flash Rigs') {
            steps {
                script {
                    // Create a map to hold the jobs that will run in parallel
                    def parallelJobs = [:]

                    // Combine all rig parameters into a single string.
                    def allRigs = "${params.CI_RIGS} ${params.USB_RIGS} ${params.DEBUG_RIGS}".trim()

                    // Split the combined string into a list of rig names, handling empty strings.
                    def rigList = allRigs.split(' ').findAll { it.trim() }

                    // Create a set of debug rigs for efficient lookups.
                    def debugRigs = params.DEBUG_RIGS.split(' ').collect { it.trim() }.toSet()


                    rigList.each { rigName ->
                        def cleanedRigName = rigName.trim()
                        parallelJobs["${cleanedRigName}"] = {
                            node(rigName) {
                                stage("Flash ${cleanedRigName}") {
                                    script {
                                        checkout([$class: 'GitSCM',
                                                    branches: [[name: "${params.TEST_BRANCH}"]],
                                                    extensions: [
                                                        [$class: 'WipeWorkspace']
                                                    ],
                                                    userRemoteConfigs: [[credentialsId: 'Lumira-Jenkins', url: 'https://github.com/Roche-Lumira/InstrumentTestAuto.git']]
                                        ])
                                        withCredentials([string(credentialsId: 'GitHub_Freya_Content_Read_Only', variable: 'GITHUB_API_TOKEN')]) {
                                            sh "${env.PYTHON_BINARY} -m pip install -r ${env.PYTHON_REQUIREMENTS}"
                                            if (debugRigs.contains(cleanedRigName)) {
                                                // Use withEnv to set the environment variable for this specific step.
                                                // The change will persist for all commands inside this block.
                                                withEnv(["RELEASE_TO_ENSURE=${env.RELEASE_TO_ENSURE}:Debug"]) {
                                                    sh "PYTHONPATH=${WORKSPACE} ${env.PYTHON_BINARY} ci_scripts/flash_if_needed_and_run_test.py"
                                                }
                                            } else {
                                                sh "PYTHONPATH=${WORKSPACE} ${env.PYTHON_BINARY} ci_scripts/flash_if_needed_and_run_test.py"
                                            }
                                        }
                                    }
                                }
                            }
                        }
                    }

                    // Run all the jobs in parallel
                    parallel parallelJobs
                }
            }
            post {
                failure {
                    script {
                        error "Testing failed, exiting now..."
                    }
                }
            }
        }
    }
}
