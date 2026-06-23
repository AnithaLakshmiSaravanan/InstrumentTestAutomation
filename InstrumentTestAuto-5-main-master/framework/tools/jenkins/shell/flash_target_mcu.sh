#!/bin/bash

export FLASH_FILE=${TOOLS_PATH}/8256_9538_Flash_stm32f7x7.bin

mv -f ${WORKSPACE}/8256_9536_pociFirmware_Debug.hex ${TOOLS_PATH}/8256_9536_pociFirmware.hex
ls -la ${TOOLS_PATH}
cd ${TOOLS_PATH}

python ext_hex_maker.py
python int_hex_maker.py

mv -f $TOOLS_PATH/firmware_int.hex $HOME/firmware_int.hex
mv -f $TOOLS_PATH/firmware_ext.hex $HOME/firmware_ext.hex


#run tests
cd ${PYTHONPATH}/tests_setup
nosetests -q -s --with-xunit --xunit-file=${WORKSPACE}/${RESULT_FILE}
