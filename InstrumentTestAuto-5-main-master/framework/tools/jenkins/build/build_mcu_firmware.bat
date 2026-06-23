SET /a NUM_CORES=%NUMBER_OF_PROCESSORS%-3


REM *** Build stm32f7xx_library.ewp:
%IARBUILD_PATH% "%EWP_STM32F7XXLIB_PATH%" -build %LIB_MODE% -log info -parallel %NUM_CORES% -varfile %GITHUB_REPO_PATH%\8256_pociMcu_f7_compatible\%FIRMWARE_NAME%\build\%TARGET_PLATFORM_ARGVARS%

REM *** Build tx.ewp:
%IARBUILD_PATH% "%EWP_TX_PATH%" -build %LIB_MODE% -log info -parallel %NUM_CORES% -varfile %GITHUB_REPO_PATH%\8256_pociMcu_f7_compatible\%FIRMWARE_NAME%\build\%TARGET_PLATFORM_ARGVARS%

REM *** Build gx.ewp:
%IARBUILD_PATH% "%EWP_GX_PATH%" -build %LIB_MODE% -log info -parallel %NUM_CORES% -varfile %GITHUB_REPO_PATH%\8256_pociMcu_f7_compatible\%FIRMWARE_NAME%\build\%TARGET_PLATFORM_ARGVARS%

REM *** Build fx.ewp:
%IARBUILD_PATH% "%EWP_FX_PATH%" -build %LIB_MODE% -log info -parallel %NUM_CORES% -varfile %GITHUB_REPO_PATH%\8256_pociMcu_f7_compatible\%FIRMWARE_NAME%\build\%TARGET_PLATFORM_ARGVARS%

REM *** Build ux.ewp:
if exist %EWP_UX_PATH% (
%IARBUILD_PATH% "%EWP_UX_PATH%" -build %LIB_MODE% -log info -parallel %NUM_CORES% -varfile %GITHUB_REPO_PATH%\8256_pociMcu_f7_compatible\%FIRMWARE_NAME%\build\%TARGET_PLATFORM_ARGVARS%
)

REM *** Build 8256_9536_pociFirmware.ewp:
cd %GITHUB_REPO_PATH%
%IARBUILD_PATH% "%EWP_POCIFIRMWARE_PATH%" -build %IMG_MODE% -log info -parallel %NUM_CORES% -varfile %GITHUB_REPO_PATH%\8256_pociMcu_f7_compatible\%FIRMWARE_NAME%\build\%TARGET_PLATFORM_ARGVARS%
