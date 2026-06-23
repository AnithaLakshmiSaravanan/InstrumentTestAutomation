REM *** Delete .hex files that might be lingering in the workspace:
DEL /S /F /Q *.hex, *.map, *.out
DEL /F /Q %GITHUB_REPO_PATH%\8256_pociMcu_f7_compatible\%FIRMWARE_NAME%\%OUT_FOLDER%\Exe\%FIRMWARE_NAME%.hex
DEL /F /Q %GITHUB_REPO_PATH%\8256_pociMcu_f7_compatible\%FIRMWARE_NAME%\%OUT_FOLDER%\Exe\%FIRMWARE_NAME%.map
DEL /F /Q %GITHUB_REPO_PATH%\8256_pociMcu_f7_compatible\%FIRMWARE_NAME%\%OUT_FOLDER%\Exe\%FIRMWARE_NAME%.out

REM *** Check git repo status:
cd %GITHUB_REPO_PATH%
git status
git clean -x -d -f
git rev-parse HEAD > %WORKSPACE%\firmware_git_rev.txt