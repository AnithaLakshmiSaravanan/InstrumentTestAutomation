library identifier: 'commonlib@dev',
    retriever: modernSCM([
      $class: 'GitSCMSource',
      credentialsId: 'Lumira-Jenkins',
      remote: 'https://github.com/Roche-Lumira/InstrumentTestAuto'
    ])
pipeline {
    parameters {
        string(name: 'CI_RIG', defaultValue: '', description: 'The rig label to run the test on. ')
        string(name: 'TEST_BRANCH', defaultValue: 'v5/main')
        string(name: 'TEST_PATH', defaultValue: '')
        string(name: 'RELEASE_TO_ENSURE', defaultValue: '', description: 'Github release tag, or AWS location to get the software from')
        booleanParam(name: 'FORCE_INSTALL', defaultValue: false)
    }
    agent { label "${params.CI_RIG}" }

    stages {
        stage('Run Test (flash if necessary)') {
            environment {
                PYTHON_BINARY = "python3"
                PYTHON_REQUIREMENTS = "requirements.txt"
                GITHUB_OWNER = "Roche-Lumira"
                // These GitHub variables are telling it where to retrieve builds from
                GITHUB_REPO = "instrument-firmware"
                PYTHONPATH = "${WORKSPACE}"
                RESULTS = "${WORKSPACE}/results.xml"
            }
            steps {
                script {
                    withCredentials([string(credentialsId: 'GitHub_Freya_Content_Read_Only', variable: 'GITHUB_API_TOKEN')]) {
                        currentBuild.description = "${NODE_NAME} run ${params.TEST_PATH} on SW ${params.TEST_BRANCH}"

                        sh "${env.PYTHON_BINARY} -m pip install -r ${env.PYTHON_REQUIREMENTS}"
                        sh "${env.PYTHON_BINARY} ci_scripts/flash_if_needed_and_run_test.py"
                    }
                }
            }
            post {
                always {
                    // Publish JUnit test results
                    echo "Results in ${env.RESULTS}"
                    junit "results.xml"
                }
            }
        }
    }
}
