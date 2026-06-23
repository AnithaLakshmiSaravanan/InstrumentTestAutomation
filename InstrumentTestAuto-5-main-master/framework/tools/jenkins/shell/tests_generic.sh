#!/bin/bash

err_do_logs() {
    # If it exists, zip up spdg.csv (from INR_Calculations)
    cd ${PYTHONPATH}/${TEST_SET}
    if [ -f spdg.csv ]; then
        echo "File spdg.csv exists."
        tar cvzf ${PYTHONPATH}/logs/${BUILD_TAG}_spdg.zip spdg.csv
    fi

    # Zip up the logs
    cd ${PYTHONPATH}/logs
    tar cvzf ${BUILD_TAG}_${TEST_SET}_logs.zip *.log
    exit 1
}

#run tests
cd ${PYTHONPATH}/${TEST_SET}
rm -rf ../logs || echo "logs folder didn't exist"

# if there are excluded tests ...
if [! -z "$IGNORE_FILES" ]; then
    export IGNORE_OPTION = "--ignore-files='${IGNORE_FILES}'"
fi

nosetests -q -s --with-xunit --xunit-file=$WORKSPACE/results_${TEST_SET}.xml --logging-level=DEBUG ${IGNORE_OPTION} || err_do_logs 
cd ../logs
tar cvzf ${BUILD_TAG}_${TEST_SET}_logs.zip *.log
