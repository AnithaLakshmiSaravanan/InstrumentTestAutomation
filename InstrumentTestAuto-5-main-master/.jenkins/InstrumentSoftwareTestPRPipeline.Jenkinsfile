pipeline
{
    parameters{
        string(defaultValue: 'false', name: 'APPROVAL_CHANGE', trim: true)
        string(defaultValue: 'dev', name: 'INSTRUMENT_VERSION', trim: true)
        booleanParam(name: 'UNDER_DEVELOPMENT', defaultValue: false, description: 'Are we running this as a test or not?')
        string(defaultValue: '', name: 'OVERRIDE_BUILD_LOCATION', trim: true)
        string(defaultValue: 'full_ci_rig', name: 'RIGS_TO_USE', trim: true)
    }
    environment{
        IARBUILD_PATH="C:\\Program Files (x86)\\IAR Systems\\Embedded Workbench 7.5\\common\\bin\\IarBuild.exe"
        EWP_STM32F7XXLIB_PATH = "8256_pociMcu_f7_compatible\\libraries\\stm32f7xx_library\\stm32f7xx_library.ewp"
        FIRMWARE_NAME = "8256_9536_pociFirmware"
        NUM_CORES = 6
        EWP_CRYPTOAUTHLIB_PATH = "8256_pociMcu_f7_compatible\\libraries\\cryptoauthlib\\cryptoauthlib.ewp"
        EWP_TX_PATH = "8256_pociMcu_f7_compatible\\libraries\\tx\\tx.ewp"
        EWP_GX_PATH = "8256_pociMcu_f7_compatible\\libraries\\gx\\gx.ewp"
        EWP_FX_PATH = "8256_pociMcu_f7_compatible\\libraries\\fx\\fx.ewp"
        EWP_UX_PATH = "8256_pociMcu_f7_compatible\\libraries\\ux\\ux.ewp"
        EWP_UX_FTDI_PATH = "8256_pociMcu_f7_compatible\\libraries\\ux_ftdi\\ux_ftdi.ewp"
        EWP_POCIFIRMWARE_PATH = "8256_pociMcu_f7_compatible\\${FIRMWARE_NAME}\\build\\${FIRMWARE_NAME}.ewp"
        TARGET_PLATFORM_ARGVARS = "8256_9521_pociFirmware_RevD.custom_argvars"
        TOOLS_IAR = "C:\\Program Files (x86)\\IAR Systems\\Embedded Workbench 7.5\\"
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
        stage('Prebuild'){
            options {
                skipDefaultCheckout true
            }
            steps {
                script 
                {
                        if (params.APPROVAL_CHANGE != null && !params.APPROVAL_CHANGE.toBoolean() && !params.UNDER_DEVELOPMENT) {
                            currentBuild.result = 'ABORTED'
                            error("This job was not triggered by a PR Approval")
                        }
                        try {
                            env.AWS_FULL_PATH = "${AWS_S3_BUCKET}/${BRANCH_NAME}/${BUILD_NUMBER}"
                            env.ARTIFACT_URL = "https://artifact-store.tools.lumiradx.com/${AWS_FOLDER}/${BRANCH_NAME}/${BUILD_NUMBER}/"

                            echo "PR Detected: ${BRANCH_NAME}"
                            echo "Source Branch: ${CHANGE_BRANCH}"
                            echo "Target Branch: ${CHANGE_TARGET}"
                            echo "Change Url: ${CHANGE_URL}"
                            echo "Artifacts Store: ${env.ARTIFACT_URL}"
                            echo "INSTRUMENT_VERSION: ${params.INSTRUMENT_VERSION}"
                            echo "AWS_FULL_PATH: ${env.AWS_FULL_PATH}"

                        }
                        catch (ex) {
                            currentBuild.result = 'FAILED'
                            error("This Doesnt look like a PR....")
                        }
                }
            }
        }
        stage('Github PR Checks'){
            agent { 
                label 'Codebuild' 
                }
            when {
                expression {!params.UNDER_DEVELOPMENT}
            }
            options {
                skipDefaultCheckout true
            } 
            steps{
                awsCodeBuild(
                buildSpecFile: 'buildspecs/pr.yml', 
                credentialsId: 'jenkins-codebuild', 
                credentialsType: 'jenkins', 
                envVariables: "[{JENKINS_BUILD_URL, ${BUILD_URL}},{PR_NUMBER, ${BRANCH_NAME}}, {GIT_REPO, ${env.GIT_REPO}}, {ARTIFACT_URL, ${env.ARTIFACT_URL}}]", 
                gitCloneDepthOverride: 'Full', 
                projectName: 'LambdaBuild', 
                region: 'us-east-1',
                sourceControlType: 'project', 
                sourceLocationOverride: 'https://github.com/Roche-Lumira/InstrumentTestAuto.git', 
                sourceTypeOverride: 'GITHUB', 
                sourceVersion: "${CHANGE_BRANCH}")
            }
        }
        stage('Build Instrument Software - Debug Firmware'){
            agent {
                label "Build_Slave"
            }
            when {
                expression {!params.UNDER_DEVELOPMENT}
            }
            environment{
                LIB_MODE = "Debug"
                IMG_MODE = "Debug"
                OUT_FOLDER = "Debug"
            }
            options {
                skipDefaultCheckout true
            } 
            steps{
                cleanWs()
                checkout([$class: 'GitSCM', branches: [[name: "${env.INSTRUMENT_VERSION}"]], extensions: [[$class: 'WipeWorkspace'], [$class: 'RelativeTargetDirectory', relativeTargetDir: "src"], [$class: 'GitLFSPull'], [$class: 'CloneOption', noTags: false, reference: 'D:\\GitMirror\\instrument-firmware.git', shallow: false, timeout: 30]], userRemoteConfigs: [[credentialsId: 'Lumira-Jenkins', url: 'https://github.com/Roche-Lumira/instrument-firmware.git']]])
                bat """
                    cd src 

                    REM *** Build stm32f7xx_library.ewp:
                    "%IARBUILD_PATH%" "%EWP_STM32F7XXLIB_PATH%" -build %LIB_MODE% -log info -parallel %NUM_CORES% -varfile 8256_pociMcu_f7_compatible\\%FIRMWARE_NAME%\\build\\%TARGET_PLATFORM_ARGVARS%

                    REM *** Build cryptoauthlib.ewp:
                    "%IARBUILD_PATH%" "%EWP_CRYPTOAUTHLIB_PATH%" -build %LIB_MODE% -log info -parallel %NUM_CORES% -varfile 8256_pociMcu_f7_compatible\\%FIRMWARE_NAME%\\build\\%TARGET_PLATFORM_ARGVARS%

                    REM *** Build tx.ewp:
                    "%IARBUILD_PATH%" "%EWP_TX_PATH%" -build %LIB_MODE% -log info -parallel %NUM_CORES% -varfile 8256_pociMcu_f7_compatible\\%FIRMWARE_NAME%\\build\\%TARGET_PLATFORM_ARGVARS%

                    REM *** Build gx.ewp:
                    "%IARBUILD_PATH%" "%EWP_GX_PATH%" -build %LIB_MODE% -log info -parallel %NUM_CORES% -varfile 8256_pociMcu_f7_compatible\\%FIRMWARE_NAME%\\build\\%TARGET_PLATFORM_ARGVARS%

                    REM *** Build fx.ewp:
                    "%IARBUILD_PATH%" "%EWP_FX_PATH%" -build %LIB_MODE% -log info -parallel %NUM_CORES% -varfile 8256_pociMcu_f7_compatible\\%FIRMWARE_NAME%\\build\\%TARGET_PLATFORM_ARGVARS%

                    REM *** Build ux.ewp:
                    "%IARBUILD_PATH%" "%EWP_UX_PATH%" -build %LIB_MODE% -log info -parallel %NUM_CORES% -varfile 8256_pociMcu_f7_compatible\\%FIRMWARE_NAME%\\build\\%TARGET_PLATFORM_ARGVARS%

                    REM *** Build ux_ftdi.ewp:
                    "%IARBUILD_PATH%" "%EWP_UX_FTDI_PATH%" -build %LIB_MODE% -log info -parallel %NUM_CORES% -varfile 8256_pociMcu_f7_compatible\\%FIRMWARE_NAME%\\build\\%TARGET_PLATFORM_ARGVARS%

                    REM *** Build 8256_9536_pociFirmware.ewp:
                    "%IARBUILD_PATH%" "%EWP_POCIFIRMWARE_PATH%" -build %IMG_MODE% -log info -parallel %NUM_CORES% -varfile 8256_pociMcu_f7_compatible\\%FIRMWARE_NAME%\\build\\%TARGET_PLATFORM_ARGVARS%


                """
                powershell """
                    cd src; git rev-parse --short=7 HEAD | Out-File -Filepath git.hash -Encoding utf8; cd ..
                    Start-Process "C:\\Program Files\\Amazon\\AWSCLIV2\\aws.exe" -ArgumentList "s3", "--quiet", "cp", "src\\git.hash", "${env.AWS_FULL_PATH}/Firmware/\$Env:IMG_MODE/" -NoNewWindow -Wait
                    Start-Process "C:\\Program Files\\Amazon\\AWSCLIV2\\aws.exe" -ArgumentList "s3", "--quiet", "cp", "src\\8256_pociMcu_f7_compatible\\\$Env:FIRMWARE_NAME\\\$Env:OUT_FOLDER\\Exe\\\$Env:FIRMWARE_NAME.hex", "${env.AWS_FULL_PATH}/Firmware/\$Env:IMG_MODE/" -NoNewWindow -Wait
                    Start-Process "C:\\Program Files\\Amazon\\AWSCLIV2\\aws.exe" -ArgumentList "s3", "--quiet", "cp", "src\\8256_pociMcu_f7_compatible\\\$Env:FIRMWARE_NAME\\\$Env:OUT_FOLDER\\List\\\$Env:FIRMWARE_NAME.map", "${env.AWS_FULL_PATH}/Firmware/\$Env:IMG_MODE/" -NoNewWindow -Wait
                    Start-Process "C:\\Program Files\\Amazon\\AWSCLIV2\\aws.exe" -ArgumentList "s3", "--quiet", "cp", "src\\8256_pociMcu_f7_compatible\\\$Env:FIRMWARE_NAME\\\$Env:OUT_FOLDER\\Exe\\\$Env:FIRMWARE_NAME.out", "${env.AWS_FULL_PATH}/Firmware/\$Env:IMG_MODE/" -NoNewWindow -Wait
                """
            }
            post {
                failure {
                    awsCodeBuild(buildSpecFile: 'buildspecs/prfailure.yml', credentialsId: 'jenkins-codebuild', credentialsType: 'jenkins', envVariables: "[{JENKINS_BUILD_URL, ${BUILD_URL}},{GIT_REPO, ${env.GIT_REPO}},{PR_NUMBER, ${BRANCH_NAME}},{MESSAGE, 'Failure in Debug Firmware Build'}]", gitCloneDepthOverride: 'Full', projectName: 'LambdaBuild', region: 'us-east-1', sourceControlType: 'project', sourceLocationOverride: 'https://github.com/Roche-Lumira/InstrumentTestAuto.git', sourceTypeOverride: 'GITHUB', sourceVersion: "${CHANGE_BRANCH}")
                }
            }
        }
        stage('Test'){
            parallel{
                stage('Scripted Test Stage') 
                {
                    agent {label 'Codebuild'}
                    options { skipDefaultCheckout true }
                    steps 
                    {
                        script 
                        {
                            def firstTestFailure = true
                            def parallelStages = [:]

                            // Tests ordered by approx runtime so longest running jobs start first
                            // Except very first job is the shortest one just to make sure we know if anything works, quickly
                            def listTests = [
                                [name: 'Spectrometer API Command Tests', folder: 'tests_api_spectrometer', testFiles: 'test_API_spectrum_averaging.py'],
                                [name: 'DDimer Tests', folder: 'tests_ddimer'],
                                [name: 'Covid RSV Happy Path Tests', folder: 'tests_covid_anti_rsv'],
                                [name: 'Covid Antigen Tests', folder: 'tests_covid_anti', testFiles: 'test_COVID_anti_nasal.py'],
                                [name: 'Temporal and Sub Lot Tests', folder: 'tests_temporal'],
                                [name: 'HbA1c Happy Path Tests', folder: 'tests_HbA1c', testFiles: 'test_HbA1c_QC.py test_HbA1c_venous.py'],
                                [name: 'NT ProBNP Error Path Tests', folder: 'tests_NTproBNP_errors', testFiles: 'test_NTproBNP_abort_test_on_no_door_closure.py test_NTproBNP_fluid_move_timeout_C.py test_NTproBNP_fluid_move_too_fast_B.py test_NTproBNP_hct_out_of_range.py'],
                                [name: 'INR Tests', folder: 'tests_inr'],
                                [name: 'CRP Happy Path Tests', folder: 'tests_CRP', testFiles: 'test_CRP_QC.py test_CRP_capillary.py test_CRP_capillary_japan.py test_CRP_plasma.py'],
                                [name: 'QC Policy Tests', folder: 'tests_qc_policy', testFiles: 'test_qc_policy.py'],
                                [name: 'Immuno QOS Tests', folder: 'tests_immuno', testFiles: 'test_QOS_checks_fail_abort_patient_test.py test_QOS_command.py'],
                                [name: 'API Command Tests', folder: 'tests_api', testFiles: 'test_API_immuno_aos.py test_API_pvrel.py test_API_loop_break.py'],
                                [name: 'Test Result Processing', folder: 'tests_file_system', testFiles: 'test_result.py'],
                                [name: 'Passwords Tests', folder: 'tests_password', testFiles: 'test_autologin_audit.py test_change_pwd.py test_critical_lcf.py'], // Requires Release_CI build on rig to run all test correctly, subset selected for DEBUG build
                                [name: 'Basic Tests', folder: 'tests_basic'],
                                [name: 'Units of Measure Tests', folder: 'tests_units_of_measurement', testFiles: 'test_uom_compatible_installation.py test_uom_incompatible_load_during_test.py']
                                 //[name: 'Startup Self Tests', folder: 'tests_startup'], // Future test to enable -  Requires Release_CI build on rig to run correctly
                            ]

                            for (int i = 0; i < listTests.size(); i++) 
                            {
                                def test = listTests[i] // Capture the test data for each loop iteration

                                // Define a stage for each test
                                parallelStages["${test.name}"] = 
                                {
                                    node(params.RIGS_TO_USE) {
                                        withEnv([
                                            "BUILD_TAG=Flash", 
                                            "PYTHONPATH=$WORKSPACE", 
                                            "ALLOW_LISTED_ERRORS=GUI update failure,In usbRegisterClasses line,ERROR_FILE_DELETE_FAIL,I2C2 ERROR Address A2,BAD FITLINXX FW VERSION",
                                            "ALLOW_LISTED_WARNINGS=Background Scanning disabled,RX event during transmission,Touchscreen resolution check failed,Expected fitlinxx FW,Unexpected NFC FW version,SYSTEM POWERING OFF NOW",
                                            "PYTHON_BINARY=python3",
                                        ])
                                        {
                                            try {

                                                stage("${test.name}") {
                                                    // No actions for the initial stage
                                                }

                                                // Setup Rig Stage
                                                stage("Setup ${env.NODE_NAME}") {
                                                    echo "RUNNING ON RIG: ${env.NODE_NAME}"
                                                    cleanWs()
                                                    checkout([$class: 'GitSCM', 
                                                                branches: [[name: "${CHANGE_BRANCH}"]],
                                                                extensions: [
                                                                    [$class: 'WipeWorkspace'],
                                                                    [$class: 'PreBuildMerge', options: [mergeRemote: "origin", mergeTarget: "${CHANGE_TARGET}", mergeStrategy: "default", fastForwardMode: "FF"]]
                                                                ],
                                                                userRemoteConfigs: [[credentialsId: 'Lumira-Jenkins', url: 'https://github.com/Roche-Lumira/InstrumentTestAuto.git']]
                                                    ])
                                                    sh """
                                                        ${PYTHON_BINARY} -m pip install -r requirements.txt
                                                    """
                                                }
                                                stage("Run ${test.name}") {
                                                    if (params.UNDER_DEVELOPMENT) {
                                                        ensure_release = params.OVERRIDE_BUILD_LOCATION
                                                    } else {
                                                        ensure_release = "${env.AWS_FULL_PATH}/Firmware/Debug/"
                                                    }
                                                    sh """
                                                        echo "*** ${test.name} instrument test run log ***"
                                                        export RESULTS=$WORKSPACE/results_${test.name.replaceAll(' ', '_')}.xml
                                                        export TEST_PATH="${test.get('testFiles', '')}"
                                                        export TEST_FOLDER=${test.folder}
                                                        export RELEASE_TO_ENSURE=${ensure_release}
                                                        ${PYTHON_BINARY} ci_scripts/flash_if_needed_and_run_test.py
                                                        cd logs
                                                        tar cvzf ${test.name.replaceAll(' ', '_')}_logs.zip *.log
                                                    """
                                                    junit "results_${test.name.replaceAll(' ', '_')}.xml"
                                                }
                                            } catch (Exception e) {
                                                echo "An error occurred in ${test.name}: ${e}"
                                                currentBuild.result = 'FAILURE'
                                            } finally {
                                                stage("Post Actions") {
                                                    // Post actions that will always run
                                                    archiveArtifacts "results_${test.name.replaceAll(' ', '_')}.xml,logs/*.zip"
                                                    sh """
                                                        aws s3 cp --recursive logs/ $AWS_S3_BUCKET/$BRANCH_NAME/$BUILD_NUMBER/Tests/${test.name.replaceAll(' ', '-')}/Logs/ --exclude="*" --include="*.zip"
                                                        aws s3 cp results_${test.name.replaceAll(' ', '_')}.xml $AWS_S3_BUCKET/$BRANCH_NAME/$BUILD_NUMBER/Tests/${test.name.replaceAll(' ', '-')}/Results/
                                                    """

                                                    if ((currentBuild.result == 'UNSTABLE' || currentBuild.result == 'FAILED') && firstTestFailure == true) {
                                                        firstTestFailure = false
                                                        // Actions to perform when a failure occurs
                                                        awsCodeBuild(
                                                            buildSpecFile: 'buildspecs/prfailure.yml',
                                                            credentialsId: 'jenkins-codebuild',
                                                            credentialsType: 'jenkins',
                                                            envVariables: "[{JENKINS_BUILD_URL, ${BUILD_URL}}, {PR_NUMBER, ${BRANCH_NAME}}, {GIT_REPO, ${env.GIT_REPO}}, {MESSAGE, 'CI Rig Test Failure. At least one test failed: Failure in ${test.name} : " + currentBuild.result + "'}]",
                                                            gitCloneDepthOverride: 'Full',
                                                            projectName: 'LambdaBuild',
                                                            region: 'us-east-1',
                                                            sourceControlType: 'project',
                                                            sourceLocationOverride: 'https://github.com/Roche-Lumira/InstrumentTestAuto.git',
                                                            sourceTypeOverride: 'GITHUB',
                                                            sourceVersion: "${CHANGE_BRANCH}"
                                                        )
                                                    }
                                                }
                                            }
                                        }
                                    }
                                }
                            }
                                
                            // Define parallel stages
                            parallel parallelStages
                        }
                    }
                }
            }
        }
        // Break out result publish from post actions per test and have a single result pushed to the PR as a comment
        stage('Test Result Publish Failure to PR')
        {
            agent { 
                label 'Codebuild' 
                }
            options {
                skipDefaultCheckout true
            }
            when {
                expression {currentBuild.result != 'SUCCESS' && !params.UNDER_DEVELOPMENT}
            }
            steps{
            awsCodeBuild(buildSpecFile: 'buildspecs/prfailure.yml',
                credentialsId: 'jenkins-codebuild',
                credentialsType: 'jenkins',
                envVariables: "[{JENKINS_BUILD_URL, ${BUILD_URL}}, {PR_NUMBER, ${BRANCH_NAME}}, {GIT_REPO, ${env.GIT_REPO}}, {MESSAGE, 'PR Review Pipeline (${BUILD_NUMBER}) Result : " + currentBuild.result + "'}, {ARTIFACT_URL, ${env.ARTIFACT_URL}}]",                                                    
                gitCloneDepthOverride: 'Full',
                projectName: 'LambdaBuild',
                region: 'us-east-1',
                sourceControlType: 'project',
                sourceLocationOverride: 'https://github.com/Roche-Lumira/InstrumentTestAuto.git',
                sourceTypeOverride: 'GITHUB',
                sourceVersion: "${CHANGE_BRANCH}"
            )
            }
        }
        stage('Merge PR'){
            agent { 
                label 'Codebuild' 
                }
            options {
                skipDefaultCheckout true
            }
            when {
                expression {currentBuild.result == 'SUCCESS' && !params.UNDER_DEVELOPMENT}
            } 
            steps{
                awsCodeBuild(
                buildSpecFile: 'buildspecs/prmerge.yml', 
                credentialsId: 'jenkins-codebuild', 
                credentialsType: 'jenkins', 
                envVariables: "[{JENKINS_BUILD_NUMBER, ${BUILD_NUMBER}}, {GIT_REPO, ${env.GIT_REPO}}, {JENKINS_BUILD_URL, ${BUILD_URL}}, {PR_NUMBER, ${BRANCH_NAME}}, {JOB_NAME, 'PR Pipeline Software Test Instrument Software'}]",
                gitCloneDepthOverride: 'Full', 
                projectName: 'LambdaBuild', 
                region: 'us-east-1',
                sourceControlType: 'project', 
                sourceLocationOverride: 'https://github.com/Roche-Lumira/InstrumentTestAuto.git', 
                sourceTypeOverride: 'GITHUB', 
                sourceVersion: "${CHANGE_BRANCH}")
            }
        }
        stage('Complete'){
            agent none
            options {
                skipDefaultCheckout true
            }
            steps{
                echo "Empty Stage for Completion"
            }
        }
    }
}
