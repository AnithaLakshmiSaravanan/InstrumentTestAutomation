#!/bin/bash
pip install -r "$WORKSPACE/requirements.txt"
pip install backports.functools-lru-cache
cd test_development
rm -rf ../logs || echo "logs folder didn't exist"
nosetests -q -s test_check_uut_meta.py --with-xunit --xunit-file=$WORKSPACE/results_check_uut_meta.xml --logging-level=INFO
cd ..
installed_hash=$(grep -a hash logs/framework.test.test.log | grep -oP "'hash': u'(\K[^']+)" | head -n 1)
echo "Instrument Running Firmware Version: $installed_hash"
if [ -n "$AWS_FULL_PATH" ]; then
    aws s3 cp --recursive "$AWS_FULL_PATH/Firmware/Debug/" . --exclude="*"  --include="*.hash" --include="*.hex"
else
    echo "Error: AWS_FULL_PATH not specified"
    exit 1
fi
dos2unix git.hash
hash=$(<git.hash)
echo "CI for Firmware Version: $hash"
echo "Instrument Running Firmware Version: $installed_hash"
if [ "$installed_hash" == "$hash" ]; then
    echo "Hash Match Skip Flash"
else
    echo "Hash Not Matched Flash"
    rm -f $HOME/basic_test_results_*
    bash -x ci_scripts/flash_rig.sh
    installed_hash=$(grep -aoP "MCU_SW_VER:\d+\.\d+\.\d+\.\K[0-9a-f]+" logs/framework.test.test.log)
    echo "CI for Firmware Version: $hash"
    echo "Instrument Running Firmware Version: $installed_hash"
    if [ "$installed_hash" == "$hash" ]; then
        echo "Hash Match"
    else
        echo "Hash Not Matched"
        exit 1
    fi
fi
