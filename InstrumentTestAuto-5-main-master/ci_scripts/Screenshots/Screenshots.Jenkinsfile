// Needs updating to new repos
pipeline {
    agent none
    stages {
        stage('PreCI') {
            agent { 
                label "Codebuild"
            }
            options {
                skipDefaultCheckout true
            }
            steps {
                script {
                    try {
                        env.SOURCE_ORIGIN_BRANCH = "${CHANGE_BRANCH}"
                        env.isPR = true
                        echo "PR Detected: ${BRANCH_NAME}"
                    }
                    catch (ex) {
                        env.SOURCE_ORIGIN_BRANCH = "${BRANCH_NAME}"
                        env.isPR = false
                        echo "Branch Detected: $SOURCE_ORIGIN_BRANCH"
                    }
                }
                checkout([$class: 'GitSCM', branches: [[name: "$SOURCE_ORIGIN_BRANCH"]], extensions: [[$class: 'GitLFSPull']], userRemoteConfigs: [[credentialsId: 'OpsbotAppTMFI', url: 'https://github.com/Roche-Lumira/instrument-firmware.git']]])
                sh """
                    git clean -fdx
                    ./8256_pociMcu_f7_compatible/8256_9536_pociFirmware/build/version-from-git.sh
                    zip -rq repo.zip 8256_pociMcu_f7_compatible/8256_9536_pociFirmware/code/src/gui/* 8256_pociMcu_f7_compatible/8256_9536_pociFirmware/guixDesign/* scripts/gui_helper_scripts/* 8256_pociMcu_f7_compatible/8256_9536_pociFirmware/code/unitTest/* 8256_pociMcu_f7_compatible/8256_9536_pociFirmware/code/src/* 8256_pociMcu_f7_compatible/8256_9536_pociFirmware/build/* 8256_pociMcu_f7_compatible/8256_9536_pociFirmware/docs/* .buildspecs/*
                    echo "Upload Archives"
                    aws s3 cp --quiet repo.zip s3://ldx-codebuild-jenkins-source/Roche-Lumira/instrument-firmware/Screenshots/$SOURCE_ORIGIN_BRANCH/$BUILD_NUMBER/
                """
                echo "Artifact Store: https://artifact-store.tools.lumiradx.com/Roche-Lumira/instrument-firmware/Screenshots/$SOURCE_ORIGIN_BRANCH/$BUILD_NUMBER/"
            }
        }
        stage('PreBuild') {
            parallel {
                stage("Generate GUIX Files"){
                    agent { 
                        label "Waltham-IAR-Worker"
                    }
                    options {
                        skipDefaultCheckout true
                    }
                    steps {
                        cleanWs()
                        powershell """
                            Start-Process aws -ArgumentList "s3", "--quiet", "cp", "s3://ldx-codebuild-jenkins-source/Roche-Lumira/instrument-firmware/Screenshots/$SOURCE_ORIGIN_BRANCH/$BUILD_NUMBER/repo.zip", "." -NoNewWindow -Wait
                            Start-Process "C:\\Program Files\\7-Zip\\7z.exe" -ArgumentList "x", "repo.zip", "-o.", "-y" -NoNewWindow -Wait
                            Compress-Archive -Path 8256_pociMcu_f7_compatible/8256_9536_pociFirmware/code/src/gui/generated/*.* -DestinationPath ./gui.zip
                            echo "Upload GUI Archive"
                            aws s3 cp --quiet gui.zip s3://ldx-codebuild-jenkins-source/Roche-Lumira/instrument-firmware/Screenshots/$SOURCE_ORIGIN_BRANCH/$BUILD_NUMBER/
                            echo "Upload guiState_Priv.h"
                            aws s3 cp --quiet 8256_pociMcu_f7_compatible/8256_9536_pociFirmware/code/src/gui/stateMachines/guiState_Priv.h s3://ldx-codebuild-jenkins-source/Roche-Lumira/instrument-firmware/Screenshots/$SOURCE_ORIGIN_BRANCH/$BUILD_NUMBER/
                        """                
                    }
                }
            }
        }
        stage('Build'){
            parallel {
                stage("Build Simulator"){
                    agent { 
                        label "Waltham-IAR-Worker"
                    }
                    options {
                        skipDefaultCheckout true
                    }
                    steps {
                        cleanWs()
                        powershell """
                            Start-Process aws -ArgumentList "s3", "--quiet", "cp", "s3://ldx-codebuild-jenkins-source/Roche-Lumira/instrument-firmware/Screenshots/$SOURCE_ORIGIN_BRANCH/$BUILD_NUMBER/repo.zip", "." -NoNewWindow -Wait
                            Start-Process "C:\\Program Files\\7-Zip\\7z.exe" -ArgumentList "x", "repo.zip", "-o.", "-y" -NoNewWindow -Wait
                            Start-Process aws -ArgumentList "s3", "--quiet", "cp", "s3://ldx-codebuild-jenkins-source/Roche-Lumira/instrument-firmware/Screenshots/$SOURCE_ORIGIN_BRANCH/$BUILD_NUMBER/gui.zip", "." -NoNewWindow -Wait
                            Expand-Archive -Path gui.zip -Destination 8256_pociMcu_f7_compatible/8256_9536_pociFirmware/code/src/gui/generated/ -Force
                            cd 8256_pociMcu_f7_compatible/8256_9536_pociFirmware/guixDesign/
                            &"C:\\Program Files (x86)\\Microsoft Visual Studio\\2017\\BuildTools\\MSBuild\\15.0\\Bin\\MSBuild.exe" /p:VCTargetsPath="C:\\Program Files (x86)\\MSBuild\\Microsoft.Cpp\\v4.0\\v140\\"
                            echo "Upload freyaStdPtTst.exe"
                            Start-Process aws -ArgumentList "s3", "cp", "--quiet", "Debug\\freyaStdPtTst.exe", "s3://ldx-artifact-store/Roche-Lumira/instrument-firmware/Screenshots/$SOURCE_ORIGIN_BRANCH/$BUILD_NUMBER/" -NoNewWindow -Wait
                        """
                    }
                }
            }
        }
        stage('Create parallel jobs') {
            parallel {
                stage("Parallel Jobs for Languages") {
                    steps {
                        script {
                            def languages = ['English', 'Spanish', 'German', 'Dutch', 'Danish', 'French', 'Italian', 'Portuguese', 'Swedish', 'Norwegian', 'Brazilian', 'Finnish', 'Japanese' ]
                            def parallelJobs = [:]  // Map to store parallel jobs

                            languages.each { lang ->
                                parallelJobs[lang] = {
                                    node("V5-Screenshot-Worker") {
                                        env.LANGUAGE = lang
                                        stage("Create ${lang} screenshots") {
                                            script {
                                                cleanWs()
                                                powershell """
                                                    Start-Process aws -ArgumentList "s3", "--quiet", "cp", "s3://ldx-codebuild-jenkins-source/Roche-Lumira/instrument-firmware/Screenshots/$SOURCE_ORIGIN_BRANCH/$BUILD_NUMBER/repo.zip", "." -NoNewWindow -Wait
                                                    Start-Process "C:\\Program Files\\7-Zip\\7z.exe" -ArgumentList "x", "repo.zip", "-o.", "-y" -NoNewWindow -Wait
                                                    cd scripts/gui_helper_scripts/screenshotDocker/ScreenshotTool
                                                    Start-Process aws -ArgumentList "s3", "--quiet", "cp", "s3://ldx-artifact-store/Roche-Lumira/instrument-firmware/Screenshots/$SOURCE_ORIGIN_BRANCH/$BUILD_NUMBER/freyaStdPtTst.exe", "." -NoNewWindow -Wait
                                                    \$CSV_FILES = (Get-ChildItem .\\CsvFiles\\*.csv)
                                                    foreach(\$csv_file in \$CSV_FILES){
                                                        Write-Host "Processing \$csv_file"
                                                        Start-Process python -ArgumentList "ScreenshotRun.py", "\$(\$csv_file.Directory.Name)\\\$(\$csv_file.Name)", "freyaStdPtTst.exe", "${lang}", "--nomouse", "--closeothers" -Wait
                                                    }
                                                    copy "${lang}.log" "Screenshots/${lang}"
                                                    Start-Process "C:\\Program Files\\7-Zip\\7z.exe" -ArgumentList "a", "Screenshots-${lang}.zip", "Screenshots/${lang}" -NoNewWindow -Wait
                                                    Start-Process aws -ArgumentList "s3", "--quiet", "cp", "Screenshots-${lang}.zip", "s3://ldx-artifact-store/Roche-Lumira/instrument-firmware/Screenshots/$SOURCE_ORIGIN_BRANCH/$BUILD_NUMBER/" -NoNewWindow -Wait
                                                    """
                                            }
                                        }
                                    }
                                    node("Codebuild") {
                                        env.LANGUAGE = lang
                                        stage("Check ${lang} screenshots") {
                                            if (lang != 'English' && lang != 'Japanese') {
                                                script {
                                                    awsCodeBuild(
                                                        artifactTypeOverride: 'NO_ARTIFACTS',
                                                        buildSpecFile: '.buildspecs/CheckScreenshots.yml',
                                                        computeTypeOverride: 'BUILD_GENERAL1_LARGE',
                                                        credentialsId: 'jenkins-codebuild',
                                                        credentialsType: 'jenkins',
                                                        downloadArtifacts: 'false',
                                                        envVariables: "[{JENKINS_BUILD_NUMBER, ${BUILD_NUMBER}},{BRANCH_NAME, ${SOURCE_ORIGIN_BRANCH}},{JOB_NAME, Screenshots},{LANGUAGE, ${lang}}]",
                                                        imageOverride: 'aws/codebuild/standard:6.0',
                                                        projectName: 'MultiBuild',
                                                        region: 'us-east-1',
                                                        sourceControlType: 'project',
                                                        sourceLocationOverride: "ldx-codebuild-jenkins-source/Roche-Lumira/instrument-firmware/Screenshots/$SOURCE_ORIGIN_BRANCH/$BUILD_NUMBER/repo.zip",
                                                        sourceTypeOverride: 'S3',
                                                        secondarySourcesOverride: "[{\"type\": \"S3\",\"location\": \"ldx-artifact-store/Roche-Lumira/instrument-firmware/Screenshots/$SOURCE_ORIGIN_BRANCH/$BUILD_NUMBER/Screenshots-${lang}.zip\",\"sourceIdentifier\": \"screenshots\"}]",
                                                    )
                                                }
                                            }
                                        }
                                    }
                                }
                            }
                            parallel parallelJobs  // Run jobs in parallel
                        }
                    }
                }
            }
        }
    }
}
