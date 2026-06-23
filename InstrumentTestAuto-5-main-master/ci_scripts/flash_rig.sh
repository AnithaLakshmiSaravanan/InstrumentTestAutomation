#!/usr/bin/env bash

set -euo pipefail
set -x

export DESKTOP="$HOME/Desktop"
export TOOLS_PATH="$WORKSPACE/framework/tools/nor-flasher"
export FLASH_FILE="$TOOLS_PATH/8256_9538_Flash_stm32f7x7.bin"

# We need to have copied data from a previous build job.
# It will come in as a single hex file. Rename it to a consistent name.
IMG_SRC_FILE="$(find . -name *.hex)"
mv -f "${IMG_SRC_FILE}" "$TOOLS_PATH/8256_9536_pociFirmware.hex"

ls -la "$TOOLS_PATH"
cd "$TOOLS_PATH"

# The base hex file contains two parts for "internal" and "external" NOR flashing
# Separate these out first
python ext_hex_maker.py
python int_hex_maker.py

mv -f "$TOOLS_PATH/firmware_int.hex" "$HOME/firmware_int.hex"
mv -f "$TOOLS_PATH/firmware_ext.hex" "$HOME/firmware_ext.hex"

# Run tests.
export PYTHONPATH="$WORKSPACE"

rm -rf "${WORKSPACE}/logs" || echo "Logs folder didn't exist"

cd "$WORKSPACE/tests_setup"
export LDX_TEST_XML_FILE="flash_results.xml"
bash "../ci_scripts/run_nosetests.sh" ./
