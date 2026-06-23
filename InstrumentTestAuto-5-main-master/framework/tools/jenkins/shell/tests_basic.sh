#!/bin/bash

export ALLOW_LISTED_ERRORS=${ALLOW_LISTED_ERRORS}
export ALLOW_LISTED_WARNINGS=${ALLOW_LISTED_WARNINGS}

err_do_logs(){
    cd \$1/logs
    tar cvzf ${BUILD_TAG}_basic_logs.zip *.log
    exit 1
}

cd $PYTHONPATH/tests_basic
rm -rf ../logs || echo "logs folder didn't exist"

nosetests -q -s --with-xunit --xunit-file=${WORKSPACE}/results_basic.xml --logging-level=DEBUG || err_do_logs ${PYTHONPATH}
cd ../logs
tar cvzf ${BUILD_TAG}_basic_logs.zip *.log
