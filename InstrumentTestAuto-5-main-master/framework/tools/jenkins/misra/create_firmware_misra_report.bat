REM *** Script steps for Jenkins pipeline job for C-Stat MISRA Static Analysis ***

SET IARBUILD_PATH=iarbuild.exe
SET EWP_POCIFIRMWARE_PATH=%GITHUB_REPO_PATH%\\8256_pociMcu_f7_compatible\\%FIRMWARE_NAME%\\build\\%FIRMWARE_NAME%.ewp

REM *** Check git repo status:
cd %GITHUB_REPO_PATH%
REM git status
REM git clean -x -d -f

SET /a NUM_CORES=%NUMBER_OF_PROCESSORS%-3

REM *** C-Stat Clean 8256_9536_pociFirmware.ewp:
cd %GITHUB_REPO_PATH%
%IARBUILD_PATH% "%EWP_POCIFIRMWARE_PATH%" -cstat_clean %IMG_MODE% -log info -parallel %NUM_CORES% -varfile %GITHUB_REPO_PATH%\8256_pociMcu_f7_compatible\%FIRMWARE_NAME%\build\%TARGET_PLATFORM_REV_C%

REM *** C-Stat Analyze 8256_9536_pociFirmware.ewp:
cd %GITHUB_REPO_PATH%
%IARBUILD_PATH% "%EWP_POCIFIRMWARE_PATH%" -cstat_analyze %IMG_MODE% -log info -parallel %NUM_CORES% -varfile %GITHUB_REPO_PATH%\8256_pociMcu_f7_compatible\%FIRMWARE_NAME%\build\%TARGET_PLATFORM_REV_C%

REM CD %WORKSPACE%\framework\jenkins\misra

REM SET PATH=%PATH%;C:\Program Files (x86)\IAR Systems\Embedded Workbench 7.5\arm\bin

REM ireport --db %GITHUB_REPO_PATH%\8256_pociMcu_f7_compatible\8256_9536_pociFirmware\build\Release\Obj\cstat.db --full --output misra_report.html --project 8256_9521_pociFirmware

REM python parse_misra_report.py -r misra_report.html

CD %GITHUB_REPO_PATH%\8256_pociMcu_f7_compatible\8256_9536_pociFirmware\build\Release\Obj\

python %WORKSPACE%\framework\tools\jenkins\misra\filter_cstat_database.py cstat.db
