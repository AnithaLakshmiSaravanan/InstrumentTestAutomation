pipeline {
    agent none

    parameters {
        string(
            name: 'RIG_TAG_EXPRESSION',
            defaultValue: 'full-ci-rig',
            description: 'The Jenkins label expression to target specific rigs'
        )
    }

    stages {
        stage('Sequential Calibration Backup') {
            steps {
                script {
                    // Find all nodes matching the label expression
                    def nodes = nodesByLabel(params.RIG_TAG_EXPRESSION)
                    if (!nodes) {
                        error "No nodes found matching label: ${params.RIG_TAG_EXPRESSION}"
                    }
                    for (nodeName in nodes) {
                        try {
                            node(nodeName) {
                                stage("Upload to S3 on ${nodeName}") {
                                    def rigHostname = sh(script: 'hostname', returnStdout: true).trim()
                                    echo "Processing Rig: ${rigHostname} on Node: ${nodeName}"
                                    try {
                                        sh """
                                            aws s3 cp /opt/uut_config.ini \
                                            s3://ldx-artifact-store/Roche-Lumira/instrument-firmware/Rig-Calibration/${rigHostname}/uut_config.ini \
                                            --no-progress
                                        """
                                    } catch (err) {
                                        echo "AWS upload failed on ${nodeName}: ${err}"
                                        // Continue to next node
                                    }
                                }
                            }
                        } catch (err) {
                            echo "Skipping node ${nodeName} (offline or unavailable): ${err}"
                        }
                    }
                }
            }
        }
    }
}
