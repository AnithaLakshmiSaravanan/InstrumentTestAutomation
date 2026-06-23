REM *** Run Ruby Ceedling:
set
cd %UNITTEST_PATH%
CALL setpath.bat
rmdir build /s /q
del sprint_filelist.txt
%RUBY_CEEDLING_PATH% verbosity[4] test:all
