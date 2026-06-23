// https://www.jenkins.io/doc/book/pipeline/shared-libraries/#dynamic-retrieval
library identifier: "cilib@main",
    retriever: modernSCM([
      $class: 'GitSCMSource',
      credentialsId: 'github-ldx-opsbot-pat',
      remote: "https://github.com/LumiraQuantum/CI-Pipeline-Library"
])

def modifiedChangeBranch = CHANGE_BRANCH.replaceAll('/', '_')
env.TEMP_FILE_NAME = "/tmp/${modifiedChangeBranch}--${BUILD_TAG}.files"

pipeline {
    // Run specifically on custom immuno rigs
    // We don't touch the meter so there's no interleave danger
    // Needs to usually run in the same env as a rig with all required packages
    agent { label "custom_immuno_rigs" }

    options {
        // During an `agent` directive, a full repo checkout can be performed.
        // This step prevents that from happening as we want to control the checkout location
        skipDefaultCheckout()
    }

    stages {
        stage("Checkout repo") {
            steps {
                script {
                    // from cilib library
                    checkout_repo repo_url: "https://github.com/Roche-Lumira/InstrumentTestAuto",
                        branch_name: env.CHANGE_BRANCH
                } // script
            } // steps
        }

        stage("Detect file changes") {
            steps {
                // Filter for all python files
                // Separate python2 and python3 files (default python2)
                sh "bash ${WORKSPACE}/ci/pylint/get_changes.sh"
            }
        }

        stage("Setup virtualenvs") {
            steps {
                // We need a pylint for each version of python. Since both would install a
                // "pylint" command, we need to put them in separate virtual environments
                sh "bash ${WORKSPACE}/ci/pylint/setup_virtualenv.sh"
            }
        }

        stage("Self check") {
            // If the PR made changes in ci/pylint
            // Run the check
            steps {
                sh """
                if git diff --name-only "origin/${CHANGE_TARGET}"..."origin/${CHANGE_BRANCH}" | grep -E '^ci/pylint'; then
                    bash ci/pylint/test_pylint_ci.sh
                fi
                """
            }
        }

        stage("Run pylint 2") {
            steps {
                sh "bash ${WORKSPACE}/ci/pylint/run_pylint.sh py2 '${env.TEMP_FILE_NAME}.p2files'"
            }
        }

        stage("Run pylint 3") {
            steps {
                sh "bash ${WORKSPACE}/ci/pylint/run_pylint.sh py3 '${env.TEMP_FILE_NAME}.p3files'"
            }
        }
    } // stages
} // pipeline
