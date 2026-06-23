#!/bin/bash
err_do_logs() {
    cd \$1/logs
    tar cvzf Basic_logs.zip *.log
    exit 1
}
if [ -n "$AWS_FULL_PATH" ]; then
    aws s3 cp --recursive "$AWS_FULL_PATH/Firmware/Debug/" . --exclude="*"  --include="*.hash"
else
    echo "Error: AWS_FULL_PATH not specified"
    exit 1
fi
dos2unix git.hash
hash=$(<git.hash)
cd tests_basic
rm -rf ../logs || echo "logs folder didn't exist"

if [ -f "$HOME/basic_test_results_$hash" ]; then
    echo "Skipping Basic Tests"
else
    nosetests -q -s --with-xunit --xunit-file=$WORKSPACE/results_basic.xml --logging-level=DEBUG || err_do_logs $PYTHONPATH
    cd ../logs
    tar cvzf Basic_logs.zip *.log
    touch $HOME/basic_test_results_$hash
fi
