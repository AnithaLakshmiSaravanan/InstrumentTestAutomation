'''
Created on 14 Aug 2017

@author: jgf

deals with device hardware setup flashing and resetting
deals with all GPIO functions

These methods should be called via the TestInterface class only

.. todo::

    following are in config but un used currently due to missing specification::

        [PIEZO]
        PEC=PEC
        PV=PV
        PH=PH
        PSTOP=PSTOP
        PN=PN
        PO=PO

'''

from __future__ import absolute_import

import logging
import os
import re
import subprocess
import sys
import time
from subprocess import CalledProcessError

from framework.GPIO.instrument_ctrl import InstrumentCtrl
from framework.comms import threaded_serial_comms
from framework.config.system import CONFIG
from framework.logger.logger import get_logger

# <editor-fold desc="Globals">

SERIAL = threaded_serial_comms


FILE_LOCATION = os.path.join(CONFIG.log_location, __name__ + '.log')
LOGGING = get_logger(
    __name__,
    file_location=FILE_LOCATION)

instrument = InstrumentCtrl()

PD_MAX_EXCITE = 60000  # Maximum supported excitation time (msecs)
PD_LED_WARM = 200  # Default LED warm-up/excitation time (msecs)
POWER_OFF_PRESS_DURATION = 8
POWER_ON_PRESS_DURATION = 0.5
FLASH_UUT_COMMAND = 'st-flash --format=ihex write '
FILE = CONFIG.internal_flash_location
if os.path.exists("framework/tools"):
    FRAMEWORK = "framework/tools"
elif os.path.exists("../framework/tools"):
    FRAMEWORK = "../framework/tools"
else:
    raise Exception("Framework tools directory not found.")

BOOTLOADER = f"{FRAMEWORK}/bootloader/uLoadXL.bin"
STARTUP_COMPLETED_STRING = CONFIG.get('DEFAULTS', 'STARTUP_COMPLETED_STRING')

# How long to wait for UUT to reset, in seconds.
UUT_RESET_TIME_SEC = 2.

FLASH_FILE = f"{FRAMEWORK}/nor-flasher/8256_9538_Flash_stm32f7x7.bin"
FLASH_TOOL = f"{FRAMEWORK}/nor-flasher/norflash"
if sys.platform == "win32" and os.path.exists(f"{FLASH_TOOL}.exe"):
    FLASH_TOOL = f"{FLASH_TOOL}.exe"
EXT_HEX = os.path.join(os.environ.get('HOME', '/home/pi'), "firmware_ext.hex")

HARDWARE_INIT_COMPLETE = CONFIG.get('INSTRUMENT_MESSAGES', 'HARDWARE_INIT_COMPLETE')

GIT_SHA_FULL_LOG_LINE_RE = re.compile(r"LOG: GitHubCommit SHA1 \(full\): (?P<git_sha>[0-9a-fA-F]+)")

# </editor-fold>


def power_off_uut():
    '''Power off the UUT

    .. note::

        Currently uses a static sleep to
        allow for the device to power off

    '''
    LOGGING.info("hardware.py Power Off UUT")
    instrument.power_off()


def power_on_uut(close_door=True):
    '''Power on the UUT

        :param bool close_door: Close the door before power up

        :return: console output

     .. note::

        The underlying framework is looking for a string in the log
        in order to confirm that the unit has completed startup.

    '''
    LOGGING.info("Power on UUT")
    if close_door:
        instrument.close_door()
    instrument.power_on()


def power_reset_uut():
    '''Power cycle the UUT'''
    LOGGING.info("Resetting UUT")

    output = move_head()

    if 'XMSG_COMMAND_COMPLETE' in output:
        power_off_uut()
        time.sleep(2)
        power_on_uut()
    else:
        power_on_uut()


def flash_external_nor(retries=3):
    """Flash image to external nor, using an additional process."""

    LOGGING.debug("flash_external_nor()")

    if sys.platform == "win32" and os.path.exists(FLASH_TOOL):
        with open(FLASH_TOOL, "rb") as flash_tool:
            if flash_tool.read(4) == b"\x7fELF":
                raise RuntimeError(
                    "External NOR flasher is a Linux/Raspberry Pi executable and cannot be run by Windows Python. "
                    "Run this flash step on the rig/Raspberry Pi host, or provide a Windows-compatible norflash.exe."
                )

    if os.name != "nt" and not os.access(FLASH_TOOL, os.X_OK):
        raw_command = "chmod +x %s" % FLASH_TOOL
        LOGGING.debug(raw_command)
        cmd = ["chmod", "+x", FLASH_TOOL]
        try:
            subprocess.check_call(cmd)
        except CalledProcessError as e:
            LOGGING.error("Problem making NOR flashing tool executable: {}".format(e))
            raise e

    cmd = [FLASH_TOOL, "-x", FLASH_FILE, "-n", EXT_HEX]
    LOGGING.debug(" ".join(cmd))
    for r in range(retries):
        LOGGING.info("Using NOR flash tool, this could take several minutes...")
        cmd_output = ""
        try:
            # We use a separate logger for the nor flasher since it's an external tool.
            nor_flasher_log = logging.getLogger("{}.{}".format(__name__, "NorFlasher"))

            popen = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, universal_newlines=True)
            for console_line in iter(popen.stdout.readline, ""):
                nor_flasher_log.info(console_line)
                cmd_output += console_line
                time.sleep(0.1)
                if popen.poll() is not None:
                    break

            # Poll until the norflasher closes
            while popen.poll() is None:
                time.sleep(0.5)

            # check the return code
            if popen.returncode != 0:
                raise CalledProcessError(popen.returncode, cmd)
            else:
                LOGGING.info("NOR flashing completed successfully")
                # If this does not fail we do no need to retry.
                return
        except CalledProcessError as e:
            # For some reason this results in non-zero return code.
            if "NOR flashing complete." in cmd_output:
                LOGGING.info("NOR flashing completed successfully")
                # If this does not fail we do no need to retry.
                return
            else:
                LOGGING.error("Failed to flash UUT external NOR: {}".format(e))
                if r < retries - 1:
                    LOGGING.info("Retrying NOR flash")
        finally:
            if len(cmd_output) == 0:
                LOGGING.debug("NOR flashing tool had no output")

    LOGGING.error("Number of NOR flash retries exceeded.")
    SERIAL.cleanup_serial_thread()
    # FIXME: Re-implement this for the new framework.
    # camera.cleanup_camera_thread()
    raise Exception("Number of NOR flash retries exceeded.")


def flash_uut(bin_file=FILE, retries=3):
    """Flash the UUT and reset

        :param str bin_file: path to hex file
        :param retries: number of times to retry if a failure occurs
    """

    LOGGING.info("Flashing UUT")

    cmd = FLASH_UUT_COMMAND + bin_file
    LOGGING.debug(cmd)

    for r in range(retries):
        call_out_bytes = ""
        try:
            call_out_bytes = subprocess.check_output(cmd, stderr=subprocess.STDOUT, shell=True)
        except CalledProcessError as e:
            LOGGING.error("Failed to flash UUT: {}".format(e))
            if r < retries - 1:
                LOGGING.error("Retrying UUT flash...")
                continue
        finally:
            if len(call_out_bytes) > 0:
                # We use a separate logger for the UUT flasher since it's an external tool.
                uut_flasher_log = logging.getLogger("{}.{}".format(__name__, "UutFlasher"))
            else:
                LOGGING.debug("UUT flashing tool had no output")

        call_out_decoded = call_out_bytes.decode('utf-8')
        uut_flasher_log.info(call_out_decoded)

        if "Flash written and verified" in call_out_decoded:
            call_out_split = call_out_decoded.split(os.linesep)

            for line in call_out_split:
                LOGGING.debug(line)

            LOGGING.info("Flash_written and verified")

            return
        else:
            LOGGING.error("FLASH DID NOT COMPLETE")
            if r < retries - 1:
                LOGGING.error("Retrying UUT flash...")

    LOGGING.error("Number of UUT flash retries exceeded.")
    SERIAL.cleanup_serial_thread()
    # FIXME: Re-implement this for the new framework.
    # camera.cleanup_camera_thread()
    raise Exception("Number of UUT flash retries exceeded.")

def flash_bootloader(bin_file=BOOTLOADER, retries=3):
    """Flash the UUT bootloader

        :param str bin_file: path to bin file
        :param retries: number of times to retry if a failure occurs
    """

    LOGGING.info("Flashing Bootloader")

    cmd = "st-flash write {} 0x8000000".format(bin_file)
    LOGGING.debug(cmd)

    for r in range(retries):
        call_out_bytes = ""
        try:
            call_out_bytes = subprocess.check_output(cmd, stderr=subprocess.STDOUT, shell=True)
        except CalledProcessError as e:
            LOGGING.error(f"Failed to flash Bootloader: {e.stdout.splitlines()[-2:]}")
            if r < retries - 1:
                LOGGING.error("Retrying Bootloader flash...")
                continue
        finally:
            if len(call_out_bytes) > 0:
                # We use a separate logger for the UUT flasher since it's an external tool.
                uut_flasher_log = logging.getLogger("{}.{}".format(__name__, "UutFlasher"))
                uut_flasher_log.info(call_out_bytes)
            else:
                LOGGING.debug("Bootloader flashing tool had no output")

        call_out_decoded = call_out_bytes.decode('utf-8')

        if "Flash written and verified" in call_out_decoded:
            call_out_split = call_out_decoded.split(os.linesep)

            for line in call_out_split:
                LOGGING.debug(line)

            LOGGING.info("Flash_written and verified")

            return
        else:
            LOGGING.error("FLASH DID NOT COMPLETE")
            if r < retries - 1:
                LOGGING.error("Retrying Bootloader flash...")

    LOGGING.error("Number of Bootloader flash retries exceeded.")
    SERIAL.cleanup_serial_thread()
    raise Exception("Number of Bootloader flash retries exceeded.")


def move_head(pos=0):
    '''Move head to position

        :param int pos: position to set head to

        :return: console output

        .. note:: Call home head first if decrementing head from prior position.

    '''
    msg = 'move_head to: {!s}'.format(pos)
    LOGGING.info(msg)
    command = CONFIG.get('OPTICAL_HEAD', 'SPT')
    cmd = 'INS {} {!s}'.format(command, pos)
    return cmd


def home_head():
    '''Move the head to Home Position

        :return: console output

    '''
    LOGGING.info('home_head')
    command = CONFIG.get('OPTICAL_HEAD', 'SPH')
    cmd = 'INS {}'.format(command)
#     output = SERIAL.send_command(
#         cmd, command_terminator=CONFIG.get('TERMINATORS', 'SPECTRO_MOTOR_COMPLETE'))
    return cmd
