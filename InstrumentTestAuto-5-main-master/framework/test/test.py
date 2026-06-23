"""
Created on 14 Aug 2017

@author: jgf

Provides an interface for tests

"""

from __future__ import absolute_import
from __future__ import print_function

import collections
import csv
import inspect
import json
import os
import re
import subprocess
import time
import traceback
from datetime import datetime

import numpy as np
import packaging.version
from PIL import Image

import framework.logger.logger as logger
import framework.page_objects as page_objects
import framework.page_objects.shared_objects
from framework.GPIO.gpio_constants import POWER_OFF_PRESS_DURATION
from framework.GPIO.instrument_ctrl import InstrumentCtrl
from framework.GPIO.servo_driver import set_OHCT_position
from framework.application import application
from framework.application.touch_ui import get_touch_center_command, find_object_center
from framework.assay_general.constants import (HEATER_COMMAND_COMPLETE, HEATER_COMMAND_ACCEPTED,
                                               MEAS_STATE_IDLE, SCRIPT_RESET, SCRIPT_BUF_CLR, SCRIPT_APND, SCRIPT_PRINT,
                                               SCRIPT_RUN, SCRIPT_ABORT, HOME_SCREEN_INDICATOR, LOGIN_SCREEN,
                                               SCREEN_LOGIN_2_INDICATOR)
from framework.comms.threaded_serial_comms import start_serial, \
    cleanup_serial_thread, get_buffer, send_command, set_data_mode_parsed, is_serial_active
from framework.config.system import CONFIG
from framework.config.ui_strings import UI_STRINGS
from framework.config.ui_version import UIVersion, UI_NEW, UI_OLD
from framework.data.spdg import SPDGData
from framework.hardware import hardware
from framework.hardware.hardware import GIT_SHA_FULL_LOG_LINE_RE
from framework.helpers.helpers import Command_TimeOut, TimeoutError, FreyaOutputError
from framework.immuno.immuno_constants import SPSC_COMMAND_COMPLETE
from framework.logger.logcontext import LogExtractor, SerialLogMatchFilter
from framework.nfc.nfc_device import NfcDevice
from framework.nfc.nfc_device import NfcParams
from framework.page_objects.ui_object import UIObject
from framework.test.base_constants import (
    SPECTRO_MOTOR_COMPLETE, SYSTEM_POWER_OFF, WARN_SYSTEM_POWERING_OFF,
    MAX_SYSTEM_STARTUP_TIMEOUT, HARDWARE_INIT_COMPLETE, STARTUP_COMPLETED_STRING,
    ANIM_MIN_WAIT, SPDG_CSV_PATH_FILE_NAME, MANUFACTURER_PWD, MAX_PERMITTED_TEMP,
    TARGET_DROPPED_SERIAL_DATA, XMSG_COMMAND_COMPLETE, OK_STATUS, FITLINXX_FIRMWARE_UPDATE_DONE,
    FITLINXX_APP_UPDATE_REQUIRED, PASSWORD_FIELD_INDICATOR, ISO_DATE_FORMAT, TEST_START, TEST_COMPLETE,
    FAILED_BOOTLOADER, REGEXP_TIMESTAMP, BOOTLOADER_DETECT, POWER_OFF_PROMPT, MODAL_BUTTON_BORDER_COLOUR,
    MODAL_BUTTON_AREA_HORIZONTAL_LINE_COLOUR, MODAL_RED_BANNER_COLOR, MODAL_YELLOW_BANNER_COLOR, GUI_CMD_OK,
    WARMUP_EXIT_INDICATOR, REGEXP_PIEZO_VOLTAGE, REGEXP_TIME, GET_TIME_FORMAT, SET_TIME_FORMAT, PIEZO_LOG_REGEX_PATTERN,
    REGEXP_AUDIT_PURGE_START, REGEXP_AUDIT_PURGE_DONE, AUDIT_COUNT_REGEXP, REGEXP_RESULTS_FILES)
from framework.test.nottest import nottest
from framework.test.screenshot_delimiters import END_SCREENSHOT, START_SCREENSHOT
from framework.util.type_wrappers import AttriDict

workspace = os.getenv("WORKSPACE", "")
results_folder = os.path.join(workspace, "uut_results")
JSON_RESULTS_FILE_EXT = "_TEST_RESULT.json"

CR = '\r'
XMSG_SELF_TEST_WARM_UP = "NAME:XMSG_SELF_TEST_WARM_UP"
SDMMC_FORMAT_FAILURE = "ERROR: File system SDMMC FORMAT error (FX:144)"

DEVFILE_METER = CONFIG.get('SERIAL_COMMS', 'DEVFILE_METER')

# Specify channel type for scan and SPDG
CHANNEL_TYPE_DRY = 0
CHANNEL_TYPE_WET = 1

FORCE_INSTALL = "FORCE_INSTALL"
NL = '\n'
DEBUG_TO_RELEASE_STARTUP_FACTOR = 4


class BaseTestCase(object):
    """BaseTestCase should be implemented by all test classes

        This class acts as an abstraction layer to the tests,
        all tests should use this class as an interface to the framework

        The purpose is to greatly simplify the test and allow for
        the test style to change easily while
        allowing the framework to be modular and flexible.
    """
    logging = logger.get_logger(
        __name__,
        file_location=__name__ + '.log')
    po = page_objects
    application = application
    last_serial_data = None
    nfc = None

    serial_verbose_default = True

    heater_pre_check = True
    heater_post_check = True
    clear_wireless_module = True
    power_on_during_class_setup = True
    power_off_during_class_teardown = True

    instrument = InstrumentCtrl()
    uut_powered_on = False
    uut_meta = AttriDict()
    testId = None

    flash_attempted = False
    flash_if_unresponsive = True

    @classmethod
    def setup_class(cls, nfc_tag='', nfc_fail_hard=False, disable_spectro_cal_init=False, flash_if_unresponsive=True):
        """Default setup for a test class.

            Power cycles the device ready for testing
            can be overridden in the test

            :param string nfc_tag: File name of the NFC Tag Template
            :param boolean nfc_fail_hard: True if test should fail if NFC Tag Programming fails
            :param boolean disable_spectro_cal_init: True to skip Specto Cal initialising
            :param boolean flash_if_unresponsive: True to reflash the instrument if unresponsive
        """
        cls.testId = __name__
        start_serial()
        if not disable_spectro_cal_init:
            cls.spdg_data_if = SPDGData(cls)
        for frame_info in inspect.stack():
            if frame_info[1].endswith("test/test.py"):
                cls.testId = frame_info[0].f_locals["cls"].__name__
                break

        cls.logging.info("{} : setup_class() ------------------------".format(cls.testId))

        cls.check_for_forced_flash()
        cls.flash_if_unresponsive = flash_if_unresponsive

        # Creates NFC object and powers down module
        nfc_available = cls.initialize_nfc()

        if nfc_tag == '':  # if a tag wasn't pass in then don't run the tag programmer.
            cls.logging.info("nfc_tag check blank, skipping nfc check.")
        elif not nfc_available:
            cls.logging.info("nfc programmer not available.")
        else:
            cls.logging.info("nfc_tag = {}".format(nfc_tag))
            cls.logging.info("nfc_tag verify/program requested...")
            if nfc_tag.endswith(".lct"):
                cls.overwrite_and_program_new_lot_file(lct_file_path=nfc_tag)
            else:
                nfc_result = cls.setup_nfc_tag(nfc_tag)
                if not nfc_result:
                    if nfc_fail_hard:
                        assert nfc_result, "NFC: Failed to program nfc tag"
                    else:
                        cls.logging.info("NFC: Unable to program tag - Soft Fail: Continuing")

        if cls.power_on_during_class_setup:
            powerup_serial = cls.power_on_uut()

            if cls.heater_pre_check:
                cls.restore_heater()

            time_set_cmd = "ins time {} {} {} {} {} {}".format(*datetime.now().timetuple()[:6])

            # use the correct time as some of the tests later check log date times
            cls.wait_for_serial_output("STATUS:OK_STATUS",
                                       timeout=5,
                                       wrapped_command=time_set_cmd)
        else:
            powerup_serial = ""

        cls.heater_pre_check = True  # Default back
        cls.power_on_during_class_setup = True  # Default back
        cls.get_instrument_details_for_run()
        # Sometimes instrument was aborted with qc policy etc. still in place, so make sure we clear in setup_class
        cls.clear_data_store()
        cls.logging.info("test.py setup_class completed")

        cls.powerup_serial = powerup_serial
        return powerup_serial

    @classmethod
    def teardown_class(cls, format_sd=True):
        """Default teardown for a test class.

        Power down the UUT and clear the GPIO

        This should be run as a minimum on teardown

        SD card is formatted now

        """

        serial_thread_active = is_serial_active()

        if serial_thread_active:
            cls.logging.info("{} : teardown_class() ------------------------".format(__name__))

            if cls.clear_wireless_module:
                cls.clear_data_store()

            if cls.heater_post_check:
                cls.restore_heater()
            cls.heater_post_check = True  # Default this back after every execution

            if cls.power_off_during_class_teardown:
                if format_sd:
                    cls.format_sd_card()
                else:
                    cls.power_off_uut()
            cls.power_off_during_class_teardown = True  # Default back

            cls.sleep(2)
            set_OHCT_position(1)
            cls.cleanup_serial()
            cls.logging.info("teardown_class completed")
        else:
            cls.logging.info("teardown_class no Thread")

    def setup(self):
        if self.uut_powered_on and hasattr(self, "spdg_data_if"):
            self.spdg_data_if.setup()

        self.logging.info(
            "+++++++++++++    Starting Test : {}   +++++++++++++".format(self.get_current_test_filename()))

    @staticmethod
    def check_for_forced_flash():
        expected_version = os.environ.get("SHA_TO_ENSURE", "")
        if expected_version == FORCE_INSTALL:
            # Turn off any further attempts to flash
            os.environ["SHA_TO_ENSURE"] = ""
            BaseTestCase.logging.info("Forced reinstall")
            BaseTestCase.power_off_uut()
            output = BaseTestCase.power_on_flash()
            BaseTestCase.write_meta_data_env_properties()
            return output
        return None

    @classmethod
    def power_on_flash(cls):
        BaseTestCase.logging.info("power_on_flash running")
        cls.flash_attempted = True

        get_buffer()

        BaseTestCase.flash_uut_external_nor()
        BaseTestCase.flash_uut()

        BaseTestCase.last_serial_data = None
        log = BaseTestCase.power_on_uut()
        BaseTestCase.logging.info("power_on_flash completed")
        return log

    @staticmethod
    def rewrite_bootloader():
        BaseTestCase.logging.info("rewrite_bootloader running")
        get_buffer()
        # Flashing bootloader will error out if it fails, but leaves the instrument unresponsive, needing to
        # do USB upgrade before it will boot again, so we disable the automatic flash on unresponsive for the reboots
        BaseTestCase.flash_bootloader()
        BaseTestCase.flash_if_unresponsive = False
        BaseTestCase.logging.info("rewrite_bootloader completed")

    @staticmethod
    @nottest
    def get_current_test_filename():
        if 'PYTEST_CURRENT_TEST' in os.environ:
            full_name = os.environ.get('PYTEST_CURRENT_TEST').split(' ')[0]
            test_name = full_name.split("::")[1]
            return test_name
        else:
            for frame_info in inspect.stack():
                if frame_info[1].endswith('unittest/case.py'):
                    test_id = frame_info[0].f_locals['self'].id()
                    # Extract test id, excluding optional parameters
                    BaseTestCase.testId = test_id.split(".")[-1].split('(', 1)[0]
                    return BaseTestCase.testId
            raise RuntimeError('Could not determine test case')

    @staticmethod
    def _get_current_heater_temp():
        htr_temperature = re.compile(r".*HEATER:.*Target Temp:.*Temperature: *(\d+\.?\d*).*")

        log = BaseTestCase.wait_for_serial_output(HEATER_COMMAND_COMPLETE, test_step=False,
                                                  wrapped_command="INS HTR")
        if log:
            htmp = htr_temperature.search(log)
            if htmp:
                return float(htmp.group(1))

        return MAX_PERMITTED_TEMP + 1.0

    @staticmethod
    def clear_data_store():
        """
        Ensure we clear out any pending Wireless module messages
        @return: None
        """
        BaseTestCase.wait_for_serial_output(OK_STATUS, wrapped_command="NETWORK CLEARDATASTORE")

    @staticmethod
    def restore_heater():
        def _turn_off_the_heater_and_fans():
            # Turn off heater
            BaseTestCase.wait_for_serial_output(HEATER_COMMAND_ACCEPTED, test_step=True,
                                                wrapped_command="INS HTR 0")
            BaseTestCase.wait_for_serial_output(MEAS_STATE_IDLE)

            # Wait for 5 seconds to allow heat to go down
            BaseTestCase.sleep(5)

            # Turn fans off
            BaseTestCase.wait_for_serial_output('OK_STATUS', wrapped_command='INS FAN 0', test_step=False)

        BaseTestCase.logging.info("HEATER: Performing heater restore")
        idx = 0
        heater_progression = (5, 15, 30, 60, 60, 60, 60, 60, 60, -1)
        heater_wait = heater_progression[idx]

        current_temp = BaseTestCase._get_current_heater_temp()

        while current_temp >= MAX_PERMITTED_TEMP:
            if heater_wait > 0:
                # Ensure HTR is off
                BaseTestCase.wait_for_serial_output(XMSG_COMMAND_COMPLETE, test_step=False,
                                                    wrapped_command="INS HTR 0")
                # Turn on fans
                BaseTestCase.wait_for_serial_output('OK_STATUS', wrapped_command='INS FAN 255', test_step=False)

                # Wait for heat to go down and increment the wait protocol
                BaseTestCase.sleep(heater_wait)
                idx += 1
                heater_wait = heater_progression[idx]

                # Turn fans down
                BaseTestCase.wait_for_serial_output('OK_STATUS', wrapped_command='INS FAN 100', test_step=False)

            else:
                # Don't keep cycling indefinitely.
                # If the Heater has failed to resolve by now there's a bigger issue
                _turn_off_the_heater_and_fans()
                assert False, "BaseTestCase::restore_heater: Heater Temperature too high: {:.2f} degC".format(
                    current_temp)

            current_temp = BaseTestCase._get_current_heater_temp()

        _turn_off_the_heater_and_fans()

    @staticmethod
    def get_serial_buffer():
        return get_buffer()

    @staticmethod
    def cleanup_serial():
        cleanup_serial_thread()

    @classmethod
    def do_login(cls, password, expected_msg=None, clear_timestamps=True):
        """Login helper method can be used after power on

            :param str password: Password to key in
            :param Optional str expected_msg: Message to wait for after login, default is home screen
                   (unless Mfg password, where default is login again)
            :param Optional bool clear_timestamps: Whether to clear timestamps from the returned log lines

            :return serial log
        """
        cls.wake_screen()
        serial_out = cls.touch_ui_object(cls.po.login.password_field_log1stand,
                                         wait_for='NAME:SCRN_LOGIN2', timeout=10)

        if not serial_out:
            """
                During start-up, after the login screen has been displayed, background processing
                may take a significant time causing the screen to timeout. The touch to select the
                password field may simply have woken the screen, in which case, the password entry
                would have failed - retry the password entry 
            """
            serial_out = cls.touch_ui_object(cls.po.login.password_field_log1stand,
                                             wait_for='NAME:SCRN_LOGIN2', timeout=10, clear_timestamps=clear_timestamps)

        assert serial_out, "Login Screen was not presented. Unable to Continue"

        cls.text_entry(password, start_upper=False)
        cls.logging.info('PASSWORD ENTERED')

        if expected_msg:
            return cls.touch_ui_object(cls.po.keyboard.login,
                                       wait_for=expected_msg, timeout=10, clear_timestamps=clear_timestamps)
        elif password is not MANUFACTURER_PWD:
            return cls.touch_ui_object(cls.po.keyboard.login,
                                       wait_for=HOME_SCREEN_INDICATOR, timeout=10, clear_timestamps=clear_timestamps)
        else:
            return cls.touch_ui_object(cls.po.keyboard.login,
                                       wait_for=LOGIN_SCREEN, timeout=10, clear_timestamps=clear_timestamps)

    def do_connected_login(self, username, password=None, expected_msg=HOME_SCREEN_INDICATOR, quick_access=False):
        """
        Log in as connected user with username and optional password
        @param username: str: username to log in as
        @param password: Optional str: password to enter if required
        @param expected_msg: str: what message we should expect after login attempt, e.g. home screen if successful.
                                  defaults to home screen.
        @param quick_access: bool: False if quick access is turned off, True if turned on for either general or both
                                   user levels. Defaults to False.
        @return: str: log from the pressing of the Login button onward
        """
        self.wake_screen()
        log = self.touch_ui_object(self.po.login.user_id_field_log1conn,
                                   wait_for=SCREEN_LOGIN_2_INDICATOR, timeout=30)
        # Handle the case of low power wakeup:
        if not log:
            log = self.touch_ui_object(self.po.login.user_id_field_log1conn,
                                       wait_for=SCREEN_LOGIN_2_INDICATOR, timeout=30)
            assert log, "Did not get login keyboard"
        self.logging.info("do_connected_login: Enter Username")
        self.sleep(ANIM_MIN_WAIT)
        self.text_entry(username, start_upper=True)

        if not quick_access:
            self.logging.info("do_connected_login: Not Quick Access")
            self.touch_ui_object(self.po.keyboard.kb_next_field_button)
            self.text_entry(password)
        elif quick_access and password:  # if quick access is turned on for general user only, admin needs password.
            self.logging.info("do_connected_login: Quick Access & PW")
            self.touch_ui_object(self.po.keyboard.login, wait_for=PASSWORD_FIELD_INDICATOR)
            self.text_entry(password)

        self.logging.info("do_connected_login: Press Login Button")
        login_log = self.touch_ui_object(self.po.keyboard.login, wait_for=expected_msg, timeout=10)
        return login_log

    @classmethod
    def set_autologout_time(cls, mins):
        """
        Set the time period in minutes for autologout. May need to be on login screen to be effective.
        @param mins: int: minutes to wait before autologout
        @return: str: log
        """
        return cls.settings_add_and_load([f"AutoLogout {mins}"])

    def set_instrument_region(self, region_code):
        """
        Set the Instrument region
        @param region_code: int: region code from Master Region Code Index in S-RD-DOUT-00093
        @return: None
        """
        self.wait_for_serial_output(OK_STATUS, wrapped_command="settings add region {}".format(region_code))
        self.wait_for_serial_output(OK_STATUS, wrapped_command="settings load")

    @staticmethod
    def sleep(sec):
        """Simple delay used instead of time.sleep in tests"""
        msg = " *** waiting for {!s} seconds".format(sec)
        BaseTestCase.logging.info(msg)

        with Command_TimeOut(seconds=sec) as ct:

            last_buffer = ''
            while not ct.timed_out:

                _buffer = get_buffer(False)

                if _buffer is not None and not len(_buffer) == 0:
                    msg = _buffer.replace(last_buffer, '')
                    if not len(msg.replace(NL, '')) == 0:
                        BaseTestCase.logging.info(msg)

                    last_buffer = _buffer

            msg = " *** waited for {!s} seconds".format(sec)
            BaseTestCase.logging.info(msg)

            # return the last buffer read - it may be ignored by most instances
            return last_buffer

    @classmethod
    def _get_last_serial_data(cls):
        return cls.last_serial_data

    @staticmethod
    def ensure_serial_data_buffer_started():
        """
        Make sure that the main serial data buffer has been created so we can get the very first bytes after power-on
        @return: str: serial data buffer results
        """
        return get_buffer()

    @staticmethod
    def wait_for_serial_output(
            wait_for_value,
            timeout=10,
            test_step=False,
            error_condition=False,
            wrapped_command=None,
            verbose=None,
            clear_timestamps=True
    ):
        """Wait for the console to contain a string or timeout

            :param str wait_for_value: string to wait for

            :param int timeout: timeout in seconds

            :param bool test_step: swap between test step and test

            :param str | list | bool error_condition: If found indicates an error

            :param str/function wrapped_command: a command string or function that can be called

            :param bool verbose : whether to print debug level logging of serial data

            :param bool clear_timestamps : whether to remove the timestamps from the serial data

            :return bool, string string_found: return string if wait_for_value is found or False,
                    raises TimeoutError or FreyaOutputError

        """

        cmd = False
        if verbose is None:
            verbose = BaseTestCase.serial_verbose_default

        error_message = 'Wait_for_serial_output experienced an error waiting for "{}"'.format(
            wait_for_value)

        if wrapped_command is not None:
            if isinstance(wrapped_command, str):
                cmd = wrapped_command
            if callable(wrapped_command):
                cmd = wrapped_command()

        msg = None
        err_ext = ""

        if error_condition:
            err_ext = '\n*******checking errors:= {}\n'.format(error_condition)
            msg = "Wait_for {!s}s called with string: {!s} clear_timestamps {}".format(
                timeout, wait_for_value, clear_timestamps) + err_ext

        if cmd:
            msg = 'Wait_for {!s}s command called with cmd: {!s} and string: {!s} clear_timestamps {}'.format(
                timeout, cmd, wait_for_value, clear_timestamps) + err_ext

        elif len(wait_for_value) > 0:
            msg = 'Wait_for {!s}s called with string: {!s} clear_timestamps {}'.format(
                timeout, wait_for_value, clear_timestamps) + err_ext

        if all((verbose, msg is not None)):
            BaseTestCase.logging.info(msg)

        """ local internal method which takes a buffer and checks it for the "wait_for" value
            or any errors which may be "expected"
            
            :param str wait_for: string to wait for
            
            :param str buf: buffer to search for the wait_for string or any errors
            
            :param str collated_buffer: collated buffer containing any previously received data
            
            :param str/bool cmd: False if there is no serial command to send otherwise string
            
            :param str error_condition: If found indicates an error
            
            :return bool found: True if wait_for is in the buffer
                    bool error_occurred: True if a checked for error was found in the buffer
                    str collated_buffer: value of the given collated_buffer plus the buf
        """

        def _check_buffer_for_wait_for_or_error(wait_for, buf, _collated_buffer,
                                                _cmd, _error_condition, _verbose):
            _found = False
            _error_occurred = False

            if buf is not None and len(buf) > 0:
                if _verbose:
                    BaseTestCase.logging.info(buf)
                _collated_buffer += buf
                _found = wait_for in _collated_buffer

                if (TARGET_DROPPED_SERIAL_DATA in _collated_buffer) and _cmd:
                    # Drop the previously received data, and resend the command
                    # Prepend a CR in order to ensure the proper command is seen
                    BaseTestCase.last_serial_data = None
                    _collated_buffer = ''
                    send_command(CR + _cmd)

            # Zero length Wait_for value always gets waiting serial data
            elif len(wait_for) == 0:
                _found = True
                if len(_collated_buffer) == 0:
                    _collated_buffer = None

            if _error_condition:
                if isinstance(_error_condition, str):
                    if _error_condition in _collated_buffer:
                        BaseTestCase.logging.error(f'***** FOUND ERROR CONDITION: "{_error_condition}"\n')
                        _error_occurred = True

                else:
                    for _error in _error_condition:
                        if _error in _collated_buffer:
                            BaseTestCase.logging.error(f'***** FOUND ERROR CONDITION: "{_error}"\n')
                            _error_occurred = True

            return _found, _error_occurred, _collated_buffer

        with Command_TimeOut(seconds=timeout) as ct:
            collated_buffer = ''
            error_occurred = False
            found = False

            if cmd:
                BaseTestCase.last_serial_data = None
                send_command(cmd)

            # Zero length Wait_for value always gets waiting serial data 
            elif ((len(wait_for_value) > 0) and
                  (BaseTestCase.last_serial_data is not None)):
                found, error_occurred, _ = _check_buffer_for_wait_for_or_error(
                    wait_for_value, BaseTestCase.last_serial_data,
                    '', cmd, error_condition, False)

                if all((found, not error_occurred)):
                    if verbose:
                        msg = 'Wait_for found expected item: "{}"'.format(wait_for_value)
                        BaseTestCase.logging.info(msg)
                    return ' '

            timed_out = False
            while not found and not error_occurred:
                if ct.timed_out:
                    timed_out = True

                _buffer = get_buffer()

                found, error_occurred, collated_buffer = _check_buffer_for_wait_for_or_error(
                    wait_for_value, _buffer, collated_buffer,
                    cmd, error_condition, verbose)

                if error_occurred:
                    #                     found = False
                    break

                if found:
                    if all((len(wait_for_value) > 0, verbose)):
                        msg = 'Wait_for found expected item: "{}"'.format(wait_for_value)
                        BaseTestCase.logging.info(msg)
                    break

                if timed_out:
                    msg = 'ct.timed_out waiting for:= "{}"'.format(
                        wait_for_value)
                    BaseTestCase.logging.info(msg)
                    if test_step:
                        _power_off = (SYSTEM_POWER_OFF == wait_for_value)
                        TimeoutError(msg, BaseTestCase.logging, _power_off)
                    error_occurred = True
                    break

            BaseTestCase.last_serial_data = collated_buffer

            if error_occurred:
                if not test_step:

                    BaseTestCase.logging.error(
                        '*** wait_for_serial_output returning False')
                    return False
                elif test_step:
                    BaseTestCase.logging.error(
                        '*** wait_for_serial_output raising error')
                    BaseTestCase.logging.error(error_message)
                    raise FreyaOutputError(error_message)

            if clear_timestamps:
                collated_buffer = BaseTestCase.remove_serial_data_timestamps(collated_buffer)

            BaseTestCase.last_serial_data = collated_buffer
            return collated_buffer

    @staticmethod
    def remove_serial_data_timestamps(collated_buffer):
        """ Remove the timestamp from the serial output, introduced in POC-6918, NOV 2020

        This is to restore the contents of the stream to match what it was before,
          making the output returned to tests the same as before.

        @param collated_buffer : a string or byte array representing the read serial data

        @return str or bytes : the output of the buffer, type dependent on input
        """

        if collated_buffer is None:
            return collated_buffer

        # Split for individual line-oriented processing
        # \r should have been stripped during serial read, but we cater for it nonetheless
        lines = BaseTestCase._split_on_crlf(collated_buffer)

        # No timezone offset gets appended, this pattern should suffice
        ts_pat = re.compile(r'^\[[0-9-]{10}T[0-9:.]{12}]')

        scrubbed_lines = [BaseTestCase._single_scrub(ts_pat, the_line) for the_line in lines]

        # We are satisfied that no \r should be in the output, use \n alone
        collated_buffer = '\n'.join(scrubbed_lines)

        return collated_buffer

    @staticmethod
    def _split_on_crlf(text_bytes):
        lines = []
        # text_bytes is a byte string - in Python2 this is in fact a 'str'
        #   so splitting in this way is possible
        for line in text_bytes.split('\n'):
            line = line.split('\r')
            # exactly one \r found, remove false empty line
            #   otherwise, assume deliberate use of multiple \r instances
            if len(line) == 2 and line[-1] == '':
                line = line[:-1]
            lines.extend(line)

        return lines

    @staticmethod
    def _single_scrub(ts_pat, the_line):
        serial_line_prefix = ">>> "
        found_prefix = False
        timestamp_length = 25  # including enclosing '[' and ']'
        raw_line = the_line

        if the_line.startswith(serial_line_prefix):
            found_prefix = True
            the_line = the_line[len(serial_line_prefix):]

        try:
            suspected_timestamp = str(the_line[:timestamp_length])

        except (UnicodeDecodeError, UnicodeEncodeError):
            # The initial data was certainly not a (ASCII-compatible) timestamp, do not scrub
            return raw_line

        if re.match(ts_pat, suspected_timestamp):
            the_line = the_line[timestamp_length:]

        if found_prefix:
            the_line = serial_line_prefix + the_line

        return the_line

    @staticmethod
    def format_sd_card():
        """SD card format helper method

        This function has been updated to set the security lock flag and power down the rig
        The Security Lock command will cause the SD Card to be formatted on startup
        """
        BaseTestCase.wait_for_serial_output(
            wait_for_value="POCI device locked down",
            wrapped_command="SECURITY LOCK",
            timeout=10)

        hardware.power_off_uut()

    @staticmethod
    def file_dir(directory=None):
        """list directory helper method

            :param str directory: file path and name

            :return: console output

        """

        command = application.file_dir(directory)
        output = BaseTestCase.wait_for_serial_output(
            wait_for_value=OK_STATUS,
            timeout=30,
            wrapped_command=command
        )

        return output

    @staticmethod
    def show_results(result_num):
        """show test results when result number is provided

            :param str result_num: The XXXX part in TR_XXXX.dat. The numerical part of a test result
                filename
            :return: console output

        """
        command = application.show_results(result_num)
        return BaseTestCase.wait_for_serial_output(
            wait_for_value=OK_STATUS,
            timeout=30,
            wrapped_command=command
        )

    @staticmethod
    def get_result_files():
        """Get a list of filenames for patient results


            :return list files: list of file names for patient record

        """

        results_output = BaseTestCase.file_dir('results')

        files = []

        result_output_split = results_output.split(':')

        for item in result_output_split:
            try:
                filename = item[item.index('TR_'):item.index('.dat') + 4]
            except ValueError:
                continue
            files.append(filename)

        return files

    @staticmethod
    def delete_file(file_name):
        """Delete file helper method

            :param str file_name: file path and name

            :return: console output

        """

        BaseTestCase.wait_for_serial_output(
            wait_for_value='RSP:{TYPE:file',
            timeout=10,
            test_step=False,
            error_condition=False,
            wrapped_command=application.delete_file(file_name),
            verbose=True
        )

    @staticmethod
    def initialise_time(year, month, day, hour, minute, second):
        """Initialise time after power and before any patient test

            :param int year:

            :param int month:

            :param int day:

            :param int hour:

            :param int minute:

            :param int second:

            :return: Console output

            ..todo: setup kwargs and defaults

        """

        return application.intitialise_time(year, month, day, hour, minute, second)

    @staticmethod
    def delete_results():
        """Delete all patient results

        """

        _results_folder = 'results'
        index_file = 'TR_INDEX.BIN'
        index_file_path = '{}\\{}'.format(_results_folder, index_file)

        files = BaseTestCase.get_result_files()

        BaseTestCase.logging.warn(files)
        for item in files:
            BaseTestCase.logging.warn(item)
            location = '{}\\{}'.format(_results_folder, item)
            BaseTestCase.delete_file(location)

        BaseTestCase.delete_file(index_file_path)

    @staticmethod
    def crc_file(file_name):
        """CRC file helper method

            :param str file_name: file path and name

            :return: console output

        """
        return application.crc_file(file_name)

    @staticmethod
    def touch_ui_object(item, wait_for=None, timeout=5, clear_timestamps=True, test_step=False):
        """
        Touch a UI object
        @param item: object to touch (usually a page object from framework/page_objects).
        @param wait_for: str: message to wait for after touching the object.
        @param timeout: how long to wait for the wait_for message, in seconds.
        @param clear_timestamps: bool: Whether to clear the timestamps from the log that is returned.
        @param test_step: bool: True to raise an assertion error if wait_for not found in time.

        @return: bytearray: serial log after touching object.
        """
        stack = traceback.extract_stack()
        stack_list = traceback.format_list(stack)

        # Handle one or two args
        regex_page_object = re.compile(r'self.touch_ui_object\((.*)[,)]')

        for level in stack_list:
            match = regex_page_object.search(level)
            if match:
                vars_name = match.group(1)
                msg = 'UI Touch Target: {!s}'.format(
                    vars_name.replace('self.po.', ''))
                BaseTestCase.logging.info(msg)

        BaseTestCase.logging.info('touching UI')

        time.sleep(0.5)

        if isinstance(item, tuple):
            if wait_for is None:
                wait_for = GUI_CMD_OK
            command = get_touch_center_command(item)
            ser_out = BaseTestCase.wait_for_serial_output(
                wait_for_value=wait_for,
                timeout=timeout,
                test_step=test_step,
                error_condition=False,
                wrapped_command=command,
                verbose=True,
                clear_timestamps=clear_timestamps)

            return ser_out
        elif isinstance(item, UIObject):
            return item.touch(wait_for, timeout, clear_timestamps, test_step)
        else:
            raise TypeError(f"Unexpected item type passed to touch_ui_object: {type(item)}")

    @staticmethod
    def drag(*args, offsetx=0, offsety=0, steps=5, wait_for=GUI_CMD_OK, test_step=False):
        """
        Drag from a point on the screen to an offset position

            :param tuple | UIObject args: x, y coordinates or UIObject or page object
            :param int offsetx: x offset to drag to
            :param int offsety: y offset to drag to
            :param int steps: number of steps to perform the drag in
            :param str wait_for: string to wait for after drag command
            :param bool test_step: whether to raise an assertion error if wait_for not found in time

            :return: console output
        """
        if len(args) == 2:
            x = args[0]
            y = args[1]
        elif len(args) != 1:
            raise TypeError("drag requires page object or x,y coordinates")
        elif isinstance(args[0], tuple):
            x, y = find_object_center(args[0][0], args[0][1])
        elif isinstance(args[0], UIObject):
            return args[0].drag(offsety=offsety,
                                offsetx=offsetx,
                                steps=steps,
                                wait_for=wait_for,
                                test_step=test_step)
        else:
            raise TypeError(f"Unexpected item type passed to touch_ui_object: {type(args[0])}")
        command = f"GUI DRAG {x} {y} {offsetx} {offsety} {steps}"
        return BaseTestCase.wait_for_serial_output(
            wait_for_value=wait_for,
            timeout=10,
            test_step=test_step,
            wrapped_command=command
        )

    @staticmethod
    def text_entry(type_input, wait_for='TYPE:GUI, STATUS:OK_STATUS', start_upper=False):
        """Convenience method for entering text via keyboard

            :param str type_input: string to 'type'
            :param str wait_for: string to wait for after typing, default is the standard GUI command complete message
            :param bool start_upper: whether to start with uppercase letter (default False)

        """
        try:
            msg = 'UI Text Entry String: {!s}'.format(type_input.encode('utf8'))
        except UnicodeEncodeError:
            # In case of encoding error, try to keep going
            msg = 'UI Text Entry String: <contains unicode>'
        BaseTestCase.logging.info(msg)
        buttons, commands = application.text_Entry(type_input, start_upper=start_upper)
        BaseTestCase.logging.info(commands)
        BaseTestCase.logging.info(msg)
        for x, command in enumerate(commands):
            try:
                msg = 'touching UI "{!s}"'.format(buttons[x].encode('utf8'))
                BaseTestCase.logging.info(msg)
            except IndexError:
                pass
            BaseTestCase.wait_for_serial_output(
                wait_for_value=wait_for,
                timeout=5,
                test_step=False,
                error_condition=False,
                wrapped_command=command,
                verbose=True
            )
            time.sleep(0.5)

    def factory_reset(self):
        """
        Carry out factory reset
        """
        self.logging.debug('Carrying out Factory Reset ')
        command = application.factory_reset()
        BaseTestCase.wait_for_serial_output(
            HARDWARE_INIT_COMPLETE, wrapped_command=command, timeout=25)
        BaseTestCase._wait_for_startup_to_complete()

    def send_file_to_freya(self, source_file_path, destination_directory):
        """Send a file to the Freya UUT


            :param str source_file_path: path to the source file

            :param str destination_directory: directory to place file in on Freya

        """
        if not destination_directory.startswith("\\"):
            destination_directory = "\\" + destination_directory
        self._transfer_file(file_path=source_file_path,
                            send=True, directory=destination_directory)

    def fetch_file_from_freya(self, file_to_fetch, directory_to_fetch_from):
        """Fetch a file from the Freya UUT

            Be aware that this method creates a file named as per its source
            This can cause issues on Windows systems: i.e. lot/filename

            :param str file_to_fetch: file name to fetch

            :param str directory_to_fetch_from: directory on Freya containing the file

        """
        if not directory_to_fetch_from.startswith("\\"):
            directory_to_fetch_from = "\\" + directory_to_fetch_from
        self._transfer_file(file_path=file_to_fetch,
                            send=False, directory=directory_to_fetch_from)

    @staticmethod
    def _find_file(file_src):
        fp, fn = os.path.split(file_src)

        for root, _, files in os.walk("."):
            if root.endswith(fp) and (fn in files):
                return os.path.join(root, fn)

        return None

    def _file_tx(self, file_src, folder_dest):
        if not os.path.isfile(file_src):
            # the source file doesn't exist ... so find it
            orig_file_src = file_src
            file_src = self._find_file(file_src)
            assert file_src is not None, "File {} does not exist in the test path".format(orig_file_src)

        log_msg = "Transferring {} to folder {}".format(file_src, folder_dest)
        self.logging.info(log_msg)
        self.send_file_to_freya(file_src, folder_dest)

    def _send_file(self, file_path, directory=None):
        # check file_path is a file
        if "*" in file_path:
            # ::TODO: Raise an error - we can support wild-cards in folder paths
            msg = "The Y-Modem implementation doesn't support wild-cards"
            self.logging.error(msg)
            return

        elif not os.path.isfile(file_path):
            # ::TODO: Raise file not found error?
            msg = 'The file path supplied is not a valid file'
            self.logging.error(msg)
            return

        msg = 'Ymodem sending: "{}"'.format(file_path)
        self.logging.info(msg)
        # Put the freya in receive mode...

        if directory is not None:
            command = 'FILE YRECV {}'.format(directory)
        else:
            command = 'FILE YRECV'

        set_data_mode_parsed(False)
        self.wait_for_serial_output(wait_for_value='CC',
                                    timeout=10,
                                    test_step=False,
                                    error_condition='Failed',
                                    wrapped_command=command,
                                    verbose=True)

        cleanup_serial_thread()
        time.sleep(2)
        print('****** Start the transfer')

        args = "sz -y --ymodem {} > {} < {}".format(
            file_path, DEVFILE_METER, DEVFILE_METER)
        print(args)
        try:
            subprocess.check_call(
                args, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, shell=True)
        except subprocess.CalledProcessError as e:
            msg = 'SOMETHING WENT WRONG WITH YRECV'
            print(msg)
            raise e

    def _receive_file(self, file_path, directory=None):
        msg = 'Ymodem fetching "{}"'.format(
            file_path)
        self.logging.info(msg)

        # ::TODO: work out why first char is missing (workaround)
        send_command('')
        if directory is not None:
            file_path = '{}\\{}'.format(directory, file_path)

        command = 'FILE YSEND {}'.format(file_path)

        set_data_mode_parsed(False)
        self.wait_for_serial_output(wait_for_value='CC',
                                    timeout=30,
                                    test_step=False,
                                    error_condition='Failed',
                                    wrapped_command=command,
                                    verbose=True)
        cleanup_serial_thread()
        args = 'rz -y --ymodem  > {} < {}'.format(DEVFILE_METER, DEVFILE_METER)

        try:
            subprocess.check_call(
                args, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, shell=True)
        except subprocess.CalledProcessError as e:
            msg = 'SOMETHING WENT WRONG WITH YSEND'
            print(msg)
            raise e

    def _transfer_file(self, file_path, send, directory=None, retry=True):
        """Private transfer method for Y modem
        """
        try:
            if send:
                self._send_file(file_path, directory)
            else:
                self._receive_file(file_path, directory)

            self.logging.info('****** End the transfer')
            set_data_mode_parsed()
            start_serial()

        except subprocess.CalledProcessError as e:
            if retry:
                self.logging.warning('****** Transfer failed - retrying it ... ')
                start_serial()
                self.wait_for_serial_output(">>>",
                                            wrapped_command="\r\r")

                self.sleep(5)
                self._transfer_file(file_path, send, directory, retry=False)
            else:
                raise e

    def print_script_file(self, filename):
        """
        Helper to print the script file contents from NFC tag
        """
        return self.wait_for_serial_output(
            wait_for_value="STATUS:OK_STATUS",
            timeout=20,
            wrapped_command=self.application.print_lot_script(filename)
        )

    def get_dbg_temp(self):
        """
        Helper to obtain the temperature details as string buff
        """
        return self.wait_for_serial_output(
            wait_for_value="STATUS:OK_STATUS",
            timeout=10,
            wrapped_command=self.application.get_temp_details()
        )

    def set_excitation_enabled_disabled(self, enable):
        """
            Turn the spectrometer LED ON/OFF
            
            :param int enable: 0 for Off or 1 for On
            
            :return: console output
        """
        return self.wait_for_serial_output(
            wait_for_value="TYPE:SPLED, STATUS:OK_STATUS",
            wrapped_command=self.application.set_excitation_enabled_disabled(enable)
        )

    @classmethod
    def disable_led_check(cls):
        """
            Command to disable the LED check
            
            :return: Command String
        """
        return cls.wait_for_serial_output(
            wait_for_value="TYPE:DISABLE_LED_CHECK, STATUS:OK_STATUS",
            wrapped_command=cls.application.disable_led_check()
        )

    def get_optical_calibration_values(self):
        """
        Returns optical calibration values from Freya as string buff
        """
        return self.wait_for_serial_output(
            wait_for_value="MEAS_STATE",
            timeout=15,
            wrapped_command=self.application.get_optical_cal_values_from_eeprom()
        )

    def get_optical_cal_value(self, param):
        optical_cal_data = self.get_optical_calibration_values()
        regexp = r"{}=(\d+)".format(param)
        match = re.search(regexp, optical_cal_data)
        if match:
            return match.group(1)
        else:
            return None

    def get_spectro_calibration_values(self):
        """
        Returns spectrometer calibration values from Freya as string buff
        """
        return self.wait_for_serial_output(
            wait_for_value=", }}",
            timeout=10,
            wrapped_command=self.application.spectro_get_cal_values()
        )

    @staticmethod
    def flash_process(flash_function):
        # not really wanting to wait for any serial output
        BaseTestCase.instrument.reset_stm32_programmer()
        hardware.power_on_uut(False)
        time.sleep(0.2)

        flash_function()

    @staticmethod
    def flash_uut():
        """Flash the UUT before testing"""
        BaseTestCase.flash_process(hardware.flash_uut)
        time.sleep(2)

    @staticmethod
    def flash_bootloader():
        """Flash the Bootloader """
        BaseTestCase.flash_process(hardware.flash_bootloader)
        time.sleep(2)

    @staticmethod
    def flash_uut_external_nor():
        BaseTestCase.flash_process(hardware.flash_external_nor)
        hardware.power_off_uut()

    @staticmethod
    def _clear_3line_error(wait=True):
        # Need to eliminate these as too unspecific
        BaseTestCase.po.errors.dynamic_button_3line_error.touch()
        if wait:
            BaseTestCase.sleep(ANIM_MIN_WAIT)

    @classmethod
    def clear_error_115(cls, wait=True):
        cls.po.errors.ok_button_error115.touch()
        if wait:
            cls.sleep(ANIM_MIN_WAIT)

    @staticmethod
    def _clear_8line_error(wait=True):
        BaseTestCase.touch_ui_object(BaseTestCase.po.errors.ok_button_8line_error)
        if wait:
            BaseTestCase.sleep(ANIM_MIN_WAIT)

    @staticmethod
    def _wait_for_fitlinxx_update_and_restart_complete(hardware_init_timeout=20):
        # Wait for the Fitlinxx Update Complete
        BaseTestCase.wait_for_serial_output(FITLINXX_FIRMWARE_UPDATE_DONE,
                                            timeout=120,
                                            test_step=True,
                                            verbose=True)

        # Wait for the shutdown
        BaseTestCase.wait_for_serial_output("WARN: SYSTEM POWERING OFF NOW",
                                            test_step=True,
                                            verbose=True)

        BaseTestCase.last_serial_data = None
        output = BaseTestCase.wait_for_serial_output(
            HARDWARE_INIT_COMPLETE, timeout=hardware_init_timeout, test_step=True
        )

        second_stage_output = BaseTestCase._wait_for_startup_to_complete(
            hardware_init_timeout=hardware_init_timeout
        )

        if not second_stage_output:
            output = second_stage_output
        else:
            output += second_stage_output

        return output

    @staticmethod
    def _wait_for_shutdown_and_restart_meter(hardware_init_timeout=20):
        # Wait for the shutdown
        BaseTestCase.wait_for_serial_output("WARN: SYSTEM POWERING OFF NOW",
                                            test_step=True,
                                            verbose=True)

        # Wait a few seconds for the meter to settle
        BaseTestCase.sleep(15)

        # clear the last serial data and restart the meter
        BaseTestCase.wait_for_serial_output("",
                                            verbose=True)
        BaseTestCase.last_serial_data = None
        hardware.power_on_uut()

        output = BaseTestCase.wait_for_serial_output(
            HARDWARE_INIT_COMPLETE, timeout=hardware_init_timeout, test_step=True
        )

        second_stage_output = BaseTestCase._wait_for_startup_to_complete(
            recover_sd_card_failure=False, hardware_init_timeout=hardware_init_timeout
        )

        if not second_stage_output:
            output = second_stage_output
        else:
            output += second_stage_output

        return output

    @staticmethod
    def _wait_for_startup_state_exit():
        """Wait for the meter to exit the Startup State and check SD card
           this will be followed by the login screen (Debug)
           or the Self_Tests (Release-CI)

            :return: console output

        """
        saved_last_serial_data = BaseTestCase.last_serial_data
        software_log_line = 'LOG: Software Version'

        output = BaseTestCase.wait_for_serial_output(
            'LOG: AuditLog_Init Done',
            timeout=MAX_SYSTEM_STARTUP_TIMEOUT,
            error_condition=[SDMMC_FORMAT_FAILURE])

        # adjust the timeout depending on the type of build in place
        # Release_CI goes through a Startup Self-Test
        login_screen_timeout = MAX_SYSTEM_STARTUP_TIMEOUT

        if output:
            if output == " ":
                # Handle the case where log message was already in serial data
                # in which case wait_for_serial_output returns a single space
                output = saved_last_serial_data
            output = output.replace("\r", "")
            out_list = output.split("\n")
            for line in out_list:
                if software_log_line in line:
                    if "Release-CI" in line:
                        login_screen_timeout *= DEBUG_TO_RELEASE_STARTUP_FACTOR
                        BaseTestCase.logging.info(
                            "Startup timeout: Release CI detected, amend to {}".format(login_screen_timeout))
                        break
        return login_screen_timeout, output

    @staticmethod
    def _wait_for_warmup_cycle_to_complete():
        """Wait for the spectro warmup cycle to complete

            :return: console output

        """
        output = ""

        while (WARMUP_EXIT_INDICATOR not in output) and (STARTUP_COMPLETED_STRING not in output):
            BaseTestCase.last_serial_data = None
            serial_output_data = BaseTestCase.wait_for_serial_output(SPSC_COMMAND_COMPLETE,
                                                                     timeout=60,
                                                                     error_condition=[
                                                                         UI_STRINGS.GENERAL_SELFTEST_ERROR_GUI,
                                                                         STARTUP_COMPLETED_STRING])

            if not serial_output_data:
                output += BaseTestCase.last_serial_data

                if UI_STRINGS.GENERAL_SELFTEST_ERROR_GUI in BaseTestCase.last_serial_data:
                    # Failed Self-Tests : Clear the Error
                    return output

                if STARTUP_COMPLETED_STRING in BaseTestCase.last_serial_data:
                    # Startup has completed
                    return output

                # Unexpected Error
                BaseTestCase.logging.error(
                    "Expected Failure Dialog or Spectro Channel Scan Complete during warm up, found neither")
                BaseTestCase.last_serial_data = output
                return False

            else:
                output += serial_output_data

        return output

    @staticmethod
    def _wait_for_startup_to_complete(recover_sd_card_failure=True, hardware_init_timeout=20, warmup_ends=False):
        """Wait for startup to complete and the rig to display the Login Screen

            :return: console output

        """
        BaseTestCase.logging.debug("_wait_for_startup_to_complete")

        unexpected_restart_msg = "Unexpected restart detected during startup"
        irrecoverable_sdmmc_failure = "Meter experienced an irrecoverable SDMMC FORMAT error during startup"

        login_screen_timeout, output = BaseTestCase._wait_for_startup_state_exit()

        if not output:
            if SDMMC_FORMAT_FAILURE in BaseTestCase.last_serial_data:
                if recover_sd_card_failure:
                    BaseTestCase.logging.info("Detected SD card failure, recovering")
                    return BaseTestCase._wait_for_shutdown_and_restart_meter()

                assert False, irrecoverable_sdmmc_failure

            assert WARN_SYSTEM_POWERING_OFF not in BaseTestCase.last_serial_data, unexpected_restart_msg

        else:
            # Check if correct version is installed
            expected_version = os.environ.get("SHA_TO_ENSURE", "")
            if expected_version:
                # Turn off any further attempts to flash
                os.environ["SHA_TO_ENSURE"] = ""
                BaseTestCase.logging.info("Ensure SHA is: {}".format(expected_version))
                version_good = BaseTestCase.version_hash_matches(expected_version, output)
                if not version_good:
                    BaseTestCase.power_off_uut()
                    output = BaseTestCase.power_on_flash()
                    BaseTestCase.write_meta_data_env_properties()

            serial_output_data = False
            while (not serial_output_data) and (STARTUP_COMPLETED_STRING not in output):
                BaseTestCase.last_serial_data = None
                serial_output_data = BaseTestCase.wait_for_serial_output(STARTUP_COMPLETED_STRING,
                                                                         timeout=login_screen_timeout,
                                                                         error_condition=[
                                                                             UI_STRINGS.GENERAL_SELFTEST_ERROR_GUI,
                                                                             XMSG_SELF_TEST_WARM_UP,
                                                                             SDMMC_FORMAT_FAILURE,
                                                                             FITLINXX_APP_UPDATE_REQUIRED])

                if not serial_output_data:
                    output += BaseTestCase.last_serial_data

                    if XMSG_SELF_TEST_WARM_UP in BaseTestCase.last_serial_data:
                        if warmup_ends:
                            return output
                        # Entered WarmUp Cycle
                        warmup_cycle_output = BaseTestCase._wait_for_warmup_cycle_to_complete()
                        login_screen_timeout = 90

                        if not warmup_cycle_output:
                            BaseTestCase.last_serial_data = output + str(BaseTestCase.last_serial_data)
                            assert WARN_SYSTEM_POWERING_OFF not in BaseTestCase.last_serial_data, unexpected_restart_msg
                            return False

                        else:
                            output += warmup_cycle_output
                            if UI_STRINGS.GENERAL_SELFTEST_ERROR_GUI in warmup_cycle_output:
                                # Failed Self-Tests : Clear the Error
                                BaseTestCase.sleep(1.0)
                                # NB the startup failures error could be 115 or 68, but buttons close enough probably
                                BaseTestCase.clear_error_115(wait=False)
                                login_screen_timeout = 30

                    elif FITLINXX_APP_UPDATE_REQUIRED in BaseTestCase.last_serial_data:
                        return BaseTestCase._wait_for_fitlinxx_update_and_restart_complete(
                            hardware_init_timeout=hardware_init_timeout
                        )

                    elif SDMMC_FORMAT_FAILURE in BaseTestCase.last_serial_data:
                        if recover_sd_card_failure:
                            BaseTestCase.logging.info("Detected SD card failure, recovering")
                            return BaseTestCase._wait_for_shutdown_and_restart_meter(
                                hardware_init_timeout=hardware_init_timeout
                            )

                        assert False, irrecoverable_sdmmc_failure

                    elif UI_STRINGS.GENERAL_SELFTEST_ERROR_GUI in BaseTestCase.last_serial_data:
                        # Failed Self-Tests : Clear the Error
                        BaseTestCase.sleep(1.0)
                        # NB the startup failures error could be 115 or 68, but buttons close enough probably
                        BaseTestCase.clear_error_115(wait=False)
                        login_screen_timeout = 30

                    else:
                        # Unexpected Error
                        BaseTestCase.logging.error("Expected Failure Dialog or Warm Up during start up, found neither")
                        assert WARN_SYSTEM_POWERING_OFF not in BaseTestCase.last_serial_data, unexpected_restart_msg
                        return False

                else:
                    output += serial_output_data

        return output

    @classmethod
    def initialize_nfc(cls):
        cls.logging.info("initialising nfc tag...")
        stage_name = 'NFC module - Assigning Com port'
        cls.logging.info('*** {}'.format(stage_name))
        cls.nfc = NfcDevice()
        cls.logging.info('NFC target port = {}'.format(NfcParams.nfc_port))
        result = cls.nfc.initialise_driver(NfcParams.nfc_port)
        # todo - add list of available ports here.
        if not result:
            cls.logging.info("NFC aborting during stage: {}".format(stage_name))
            return False

        return True

    @classmethod
    def program_nfc_tag(cls, command, template_file_name=''):
        if cls.nfc is None:
            cls.logging.error("NFC Module is not initialised")
            return False

        cls.logging.info("Program NFC Tag : Command = {} file='{}'".format(command, template_file_name))
        return cls.nfc.program_tag(command, template_file_name)

    @classmethod
    def setup_nfc_tag(cls, nfc_tag):
        if cls.nfc is None:
            cls.logging.error("NFC Module is not initialised")
            return False

        if not cls.nfc.initialise_driver(NfcParams.nfc_port):
            cls.logging.error("NFC Module Serial Port cannot be opened")
            return False

        target_tag_filename = nfc_tag
        stage_name = 'NFC check - Verify tag vs target'
        cls.logging.info("target nfc tag: {}".format(target_tag_filename))
        cls.logging.info('*** {}'.format(stage_name))
        result = cls.nfc.program_tag('v', target_tag_filename)

        if result:
            cls.logging.info('NFC card verified - Programming skipped.')
            return True
        else:
            tries = 2
            while tries > 0:
                stage_name = 'NFC Programming 1/3: Format tag command'
                cls.logging.info('*** {}'.format(stage_name))
                result = cls.nfc.program_tag('f')
                if not result:
                    cls.logging.info("NFC aborting during stage: {}".format(stage_name))
                    tries -= 1
                    cls.logging.info(f"{tries} attempts remaining, resetting writer")
                    cls.nfc.program_tag('s')
                    continue

                stage_name = 'NFC Programming 2/3: Write tag command'
                cls.logging.info('*** {}'.format(stage_name))
                result = cls.nfc.program_tag('w', target_tag_filename)
                if not result:
                    cls.logging.info("NFC aborting during stage: {}".format(stage_name))
                    tries -= 1
                    cls.logging.info(f"{tries} attempts remaining, resetting writer")
                    cls.nfc.program_tag('s')
                    continue

                stage_name = 'NFC Programming 3/3: Verify tag command (tag read vs expected)'
                cls.logging.info('*** {}'.format(stage_name))
                result = cls.nfc.program_tag('v', target_tag_filename)
                if not result:
                    cls.logging.info("NFC aborting during stage: {}".format(stage_name))
                    tries -= 1
                    cls.logging.info(f"{tries} attempts remaining, resetting writer")
                    cls.nfc.program_tag('s')
                    continue
                else:
                    return True
            else:
                return False

    @staticmethod
    def software_to_version_data(uut_meta):
        vdata = AttriDict()
        (
            vdata.major,
            vdata.minor,
            vdata.patch,
            vdata.hash,
            vdata.release,
        ) = uut_meta.software_version.split(".")

        for level in ["major", "minor", "patch"]:
            vdata[level] = int(vdata[level])

        try:
            vdata["combined"] = packaging.version.Version(f"{vdata.major}.{vdata.minor}.{vdata.patch}.{vdata.release}")
        except packaging.version.InvalidVersion:
            vdata["combined"] = packaging.version.Version(f"{vdata.major}.{vdata.minor}.{vdata.patch}")

        is_rebranded = vdata.combined >= packaging.version.Version("2.0.0a1")
        vdata["rebrand"] = is_rebranded
        UIVersion.ui_version = UI_NEW if is_rebranded else UI_OLD
        BaseTestCase.logging.info(
            f"test.py software_to_version_data {uut_meta.software_version} UI version {UIVersion.ui_version}")

        return vdata

    @staticmethod
    def set_uut_info(log_lines):
        uut_meta = AttriDict()

        info_headers = [
            "Platform",
            "Hardware",
            "Software Version",
            "Software Checksum",
            "CPLD ID",
            "CPLD Version",
            "CPLD build date",
        ]

        # Search backwards so we get most relevant (i.e. recent) startup matched first
        log_lines.reverse()
        for h in info_headers:
            found_header = False
            p = r"[0-9\[\]T:\.-]*LOG:\s+{}\s*:\s*(.+)".format(h)
            for line in log_lines:
                m = re.match(p, line)
                if m:
                    property_name = h.lower().replace(" ", "_")
                    uut_meta[property_name] = m.group(1)
                    found_header = True
                    break
            assert found_header, (f"Could not find '{p}' in startup log output lines:\n{log_lines}"
                                  f"\n*** END OF LOG LINES ***")

        uut_meta.version = BaseTestCase.software_to_version_data(uut_meta)

        BaseTestCase.logging.debug("Attributed data: {}".format(uut_meta))
        BaseTestCase.uut_meta = uut_meta

    @staticmethod
    def write_meta_data_env_properties(folder=None, properties_file=None):
        if folder is None:
            folder = os.getenv("WORKSPACE", "/tmp")

        if properties_file is None:
            properties_file = "UUT_META_DATA.properties"

        file_path = os.path.join(folder, properties_file)

        info_headers = [
            "Platform",
            "Hardware",
            "Software Version",
            "Software Checksum",
            "CPLD ID",
            "CPLD Version",
            "CPLD build date",
        ]

        with open(file_path, "w") as prop_file:
            for h in info_headers:
                property_name = h.lower().replace(" ", "_")
                env_name = property_name.upper()

                if hasattr(BaseTestCase.uut_meta, property_name):
                    prop_file.write("{} = {}\n".format(env_name, BaseTestCase.uut_meta[property_name]))

            if hasattr(BaseTestCase.uut_meta, "version"):
                for level in ["major", "minor", "patch", "hash", "release"]:
                    env_name = "VERSION_{}".format(level.upper())
                    prop_file.write("{} = {}\n".format(env_name, BaseTestCase.uut_meta.version[level]))

    @staticmethod
    def load_meta_data_env_properties(folder=None, properties_file=None):
        if folder is None:
            folder = os.getenv("WORKSPACE", "/tmp")

        if properties_file is None:
            properties_file = "UUT_META_DATA.properties"

        file_path = os.path.join(folder, properties_file)

        if os.path.isfile(file_path):
            info_headers = [
                "Platform",
                "Hardware",
                "Software Version",
                "Software Checksum",
                "CPLD ID",
                "CPLD Version",
                "CPLD build date",
            ]

            properties = {}
            env_map = [h.lower().replace(" ", "_") for h in info_headers]
            env_map = {h.upper(): h for h in env_map}

            with open(file_path, "r") as prop_file:
                lines = prop_file.readlines()
                for line in lines:
                    (k, v) = line.strip().split(" = ")
                    properties[k] = v

            for env_name, property_name in env_map.items():
                if ((not hasattr(BaseTestCase.uut_meta, property_name)) and
                        (env_name in properties)):
                    BaseTestCase.uut_meta[property_name] = properties[env_name]

            if hasattr(BaseTestCase.uut_meta, "software_version"):
                BaseTestCase.uut_meta.version = BaseTestCase.software_to_version_data(BaseTestCase.uut_meta)

    @classmethod
    def hash_compare(cls, expected_version, installed_version):
        return installed_version.startswith(expected_version)

    @classmethod
    def version_hash_matches(cls, expected_version, log):
        """
        Compare the actual installed version SHA hash with the expected version and determine if we need to flash
        @param expected_version: str: Full SHA hash of version that should be on the instrument, blank ("") for any ver
        @param log: str: Startup log with SHA in it
        @return: False if we need to upgrade, True if we can continue without upgrade
        """
        expected_version = expected_version.strip()
        if expected_version:
            match = re.search(GIT_SHA_FULL_LOG_LINE_RE, log)
            if not match:
                if expected_version:
                    cls.logging.info("Could not find git SHA in log output, reflashing as precaution")
                    return False
                else:
                    cls.logging.info("Could not find git SHA in log output, but no expected SHA set so continuing")
                    return True
            installed_version = match.group("git_sha").strip()
            cls.logging.info("Expecting SHA {}\nInstalled SHA {}".format(expected_version, installed_version))
            return cls.hash_compare(expected_version, installed_version)
        else:
            return True

    @classmethod
    def power_on_uut(cls, hardware_init_timeout=20, interrupt=None, error_condition=False, warmup_ends=False):
        """Powers on the UUT

            :param int hardware_init_timeout: Timeout in seconds to wait for `HARDWARE_INIT_COMPLETE`.
            :param function interrupt: If set, interrupt startup with this function (after HW init)
            :param Optional str error_condition: if set, we just expect a bootloader error in first stage,
                   of the string given as argument. If false, we expect normal boot up.
            :param bool warmup_ends: if True, return after warmup cycle completes, otherwise wait for full startup

            :return: console output

        """
        cls.bootloader_detected = None
        # Ensure the buffer is clear
        cls.ensure_serial_data_buffer_started()
        set_OHCT_position(1)
        hardware.power_on_uut()

        filter_pat = (r"[0-9\[\]T:\.-]*LOG:\s+(Platform|Hardware|Software (?:Version|Checksum)" +
                      r"|CPLD\s+(?:ID|Version|build date))\s*:")
        info_filter = SerialLogMatchFilter(filter_pat)

        with LogExtractor(info_filter) as info_extractor:
            try:
                cls.last_serial_data = ""
                output = BaseTestCase.wait_for_serial_output(
                    HARDWARE_INIT_COMPLETE, timeout=hardware_init_timeout, test_step=False,
                    error_condition=error_condition
                )
                if output is False and error_condition:
                    return False
            except Exception as e:
                BaseTestCase.logging.info(f"Hardware init wait failed: {e}")
                output = False

            BaseTestCase.logging.info("power_on_uut:: output = {}".format(output))
            if not output:
                # probably because the rig was already powered on
                BaseTestCase.logging.info("Instrument (probably) already on, restarting")
                BaseTestCase.power_off_uut()
                BaseTestCase.sleep(1.0)
                info_extractor.clear()

                hardware.power_on_uut()
                # If we fail to get the startup log messages, attempt to reflash
                BaseTestCase.last_serial_data = None
                output = BaseTestCase.wait_for_serial_output(
                    HARDWARE_INIT_COMPLETE, timeout=hardware_init_timeout, test_step=False,
                    error_condition=FAILED_BOOTLOADER,
                )
                if output is False and cls.flash_if_unresponsive:
                    if cls.flash_attempted:
                        # We already reflashed once, don't try again
                        BaseTestCase.logging.error("Instrument is not starting even after reflashing")
                        raise Exception("Instrument is not starting after reflashing")
                    else:
                        BaseTestCase.logging.info("Instrument is not starting, attempt reflashing")
                        # Turn off any further attempts to flash
                        os.environ["SHA_TO_ENSURE"] = ""
                        cls.power_off_uut()
                        output = cls.power_on_flash()
                        cls.write_meta_data_env_properties()
                        return output

            # By now we should have reached hardware init
            # Check for bootloader
            if output:
                cls.bootloader_detected = BOOTLOADER_DETECT in output

            if interrupt:
                interrupt_output = interrupt()
                return interrupt_output

            second_stage_output = BaseTestCase._wait_for_startup_to_complete(
                hardware_init_timeout=hardware_init_timeout, warmup_ends=warmup_ends
            )
            if not second_stage_output:
                output = second_stage_output
            else:
                output += second_stage_output
            BaseTestCase.initialise_time(*datetime.now().timetuple()[:6])

            # The LogExtractor is capturing log output chunks (with extra surrounding data therefore)
            # Get all the lines, filtering them using the same matching filter to perform
            #  actual extraction.

            info_data = info_extractor.matched_log_lines(lambda line: re.match(filter_pat, line))
            BaseTestCase.set_uut_info(info_data)

        BaseTestCase.uut_powered_on = True if output else False
        return output

    @staticmethod
    def power_off_uut():
        """Powers off the UUT

            :return: serial output resulting from the power down procedure or False if Hard Shutdown occurred

        """
        BaseTestCase.logging.debug(' ********** ENTERED POWER OFF')

        try:
            output = BaseTestCase.wait_for_serial_output(
                wait_for_value=POWER_OFF_PROMPT,
                timeout=POWER_OFF_PRESS_DURATION,
                wrapped_command=BaseTestCase.instrument.press_power_button)
        except Exception as e:
            BaseTestCase.logging.info(f"Power off wait failed: {e}")
            output = False

        BaseTestCase.instrument.release_power_button()

        if output:
            BaseTestCase.logging.debug(' ********** CONFIRM POWER OFF')
            # Just in case something left in serial buffer from a previous test that didn't tear down cleanly,
            # send something to flush the buffer
            clear_serial = BaseTestCase.wait_for_serial_output(OK_STATUS, wrapped_command="INS MSG", timeout=5)
            if clear_serial:
                # If clear_serial is false we already waited 5s for its timeout, otherwise:
                BaseTestCase.sleep(ANIM_MIN_WAIT)

            serial_output = BaseTestCase.touch_ui_object(
                BaseTestCase.po.alerts.alert010_power_off.power_off_confirm_button,
                wait_for=SYSTEM_POWER_OFF
            )

            output = output + str(serial_output) if serial_output else serial_output

        BaseTestCase.uut_powered_on = False
        BaseTestCase.logging.debug(' ********** NOW POWERED OFF')

        return output

    @staticmethod
    def restart_uut(sleep=10, sleep_after=15, warmup_ends=False):
        """ Turn UUT off and on again. The sleeps appear to be necessary to make this work reliably
            Sleep after power on is due to POCBUG-2016, which won't be fixed.
        """
        BaseTestCase.power_off_uut()
        BaseTestCase.sleep(sleep)
        power_on_output = BaseTestCase.power_on_uut(warmup_ends=warmup_ends)
        BaseTestCase.sleep(sleep_after)
        return power_on_output

    @staticmethod
    def get_raw_version():
        """Gets the raw out put from the UUT version request

            :return: raw output from the UUT resulting from the version command

        """
        return application.get_version()

    @staticmethod
    def get_version():
        """Gets the raw output from the UUT version request

            :return: string the raw output from the UUT resulting from the version command

        """
        return BaseTestCase.get_raw_version()

    @staticmethod
    def get_hardware_version():
        """ returns the hardware version from config structure
        """
        return CONFIG.hardware_version

    @staticmethod
    def get_uut_commands_list():
        """Gets the raw output from the UUT list commands request

            :return: string the raw output from the UUT resulting from the list command

        """
        return application.get_uut_commands_list()

    def _output_spdg_data(self, spdg_data, spatial_or_temporal="temporal", wet_or_dry="dry", channel=None,
                          led_lvl=None):
        csv_filename = os.path.join(os.environ["WORKSPACE"],
                                    "{}_{}_{}_{}{}spdg.csv".format(self.testId,
                                                                   spatial_or_temporal,
                                                                   wet_or_dry,
                                                                   "" if channel is None else "ch{}_".format(channel),
                                                                   "" if led_lvl is None else "led{}_".format(led_lvl)
                                                                   ))

        with open(csv_filename, "w") as csv_f:
            data_writer = csv.writer(csv_f, delimiter=',', quotechar='"', quoting=csv.QUOTE_MINIMAL)
            for csv_data in spdg_data:
                data_writer.writerow(csv_data)

        return csv_filename

    def get_spdg(self, data_type=4, channel=0, wet_dry=0, fail_fast=False, verbose=False):
        """ Perform SPDG scan

        @param data_type : 4 for temporal, 5 for spatial

        @param channel : 0-3 , the channel to read

        @param wet_dry : a dry (0) or wet (1) scan
        """
        self.spdg_data_if.scan(data_type=data_type, channel=channel, wet_dry=wet_dry, fail_fast=fail_fast,
                               verbose=verbose)

        points, spdg_data = self.spdg_data_if.csv(data_type, channel, wet_dry, fail_fast, verbose)
        return points > 0, spdg_data[0]

    @staticmethod
    def transpose_spdg(spectra_data, file_name=None, mode='w'):
        if not file_name:
            file_name = SPDG_CSV_PATH_FILE_NAME

        with open(file_name, mode) as outfile:
            # Write header
            outfile.write('scan/time(s),')

            for i in range(1, 27, 1):
                scan_id = '%d,' % i
                outfile.write(scan_id)
            outfile.write('\r\n')

            counter = 0

            for item in spectra_data:
                si = ['{:.4f}'.format(i) for i in item]
                time_of_scan = (counter * 0.1)
                time_id = '%.1f,' % time_of_scan
                outfile.write(time_id)
                outfile.write(','.join(si))
                outfile.write('\r\n')
                counter += 1

    def calc_inr_stdd(self, point_one='', point_two='', threshold=''):
        """Function for setting the params for calculating the
            standard deviation on baseline.

            :param int point_one: first point to start calculating the STDD

            :param int point_two: second point to end calculating the STDD

            :param float threshold: threshold for the stdd on baseline.

            :return: console output

        """

        wait_for = 'RSP:{TYPE:CALC_INR_STDD, STATUS:OK_STATUS'
        command = application.calc_inr_stdd(point_one, point_two, threshold)

        output = self.wait_for_serial_output(wait_for,
                                             timeout=10,
                                             test_step=False,
                                             error_condition='ERROR_BAD_ARGS',
                                             wrapped_command=command)

        return output

    def clot_time_slope_check(self, threshold='', point_two=''):
        """Function for setting the params for calculating
            the clot time slope

            :param float threshold: threshold for slope time check.

            :param int point_two: end index when to stop calculating the slope

            :return: console output

        """

        wait_for = 'RSP:{TYPE:CTSC, STATUS:OK_STATUS'
        command = application.clot_time_slope_check(threshold, point_two)

        output = self.wait_for_serial_output(wait_for,
                                             timeout=10,
                                             test_step=False,
                                             error_condition='ERROR_BAD_ARGS',
                                             wrapped_command=command)

        return output

    @staticmethod
    def move_spectrometer_head(pos='Home'):
        """Move the spectrometer head to a given position or 'Home\'

            :param int pos: position to move to

        When moving to a position this method will Home the head first

        """

        # wait for here

        def command_run(command):

            return BaseTestCase.wait_for_serial_output(
                wait_for_value=SPECTRO_MOTOR_COMPLETE,
                timeout=15,
                wrapped_command=command
            )

        if isinstance(pos, int):
            command_run(hardware.home_head())
            return command_run(hardware.move_head(pos))
        else:
            return command_run(hardware.home_head())

    def get_bcr_string_from_payload(self):
        """send bcr read command to the device and extract the bcr string from the serial output
        :return:bcr_str
        """
        console_output = self.wait_for_serial_output(
            "SCH_STRIP_BARCODE",
            test_step=False,
            error_condition='XMSG_BARCODE_MISREAD',
            wrapped_command=application.bcr_read)

        barcode_read_result = self.get_barcode_payload_data(console_output)

        for line in barcode_read_result:
            if 'PAYLOAD' in line:
                bcr_str = re.search(r'\d+', line).group()
                return bcr_str
        return None

    @staticmethod
    def get_barcode_payload_data(serial_output_data):
        """this function removes control characters and
        filter the spaces and unwanted characters from serial output
        :param str serial_output_data:data which gets on serial output after sending ins bcrread command
        :return str barcode_payload:barcode_Payload string
        """
        nul = "\x00"
        # remove control characters
        serial_output_data = serial_output_data.replace(
            nul, "").replace("\r", "")
        # Get the data into the list(serial_output_data)
        serial_output_data = serial_output_data.split("\n")

        for line in serial_output_data:
            line = line.strip()
            if "XMSG_BARCODE_READ_RESULT" in line:
                barcode_payload = line.split(",")
                return barcode_payload
        return None

    def __exit__(self, _type, _value, _traceback):
        self.logging.info(_type)
        self.logging.info(_value)
        self.logging.info(_traceback)
        cleanup_serial_thread()

    @staticmethod
    @nottest
    def include_system_test():
        """ this function checks the system test environment variable
        to determine whether System Test functionality should be
        included
        """
        return os.environ.get("SYSTEM_TEST", False)

    @nottest
    def get_test_results_as_json_str(self):
        cwd = os.getcwd()
        self.logging.info('CWD: {}'.format(cwd))

        results_full_file_path = os.path.join(results_folder,
                                              BaseTestCase.get_current_test_filename() + JSON_RESULTS_FILE_EXT)

        try:
            with open(results_full_file_path, "r") as instrument_results_json:
                instrument_results_json_str = (json.loads(instrument_results_json.read()))
                json_results_str = json.dumps(instrument_results_json_str)
        except OSError:
            self.logging.debug("ERROR: Cannot open json results file")
            return ""

        return json_results_str

    @classmethod
    def get_network_instrument_versions(cls):
        """
        Method returns response to 'network instrumentVersions'
        """
        return cls.wait_for_serial_output(
            "RSP:{TYPE:network, STATUS:OK_STATUS,",
            test_step=False,
            timeout=10,
            error_condition='ERROR_CMD_NOT_FOUND',
            wrapped_command='network instrumentVersions')

    @classmethod
    def get_instrument_details_for_run(cls):
        """ this method gets 'network instrumentVersions' details from the instrument
        and returns the hardware version, serial number and application version

        @return: gathered_details : dict
        """

        console_output_raw = cls.get_network_instrument_versions()
        console_output = console_output_raw.replace('\r', '').split('\n')

        gathered_details = {}

        params_names = ["Instrument Hardware",
                        "Instrument Serial Number",
                        "Instrument Application"
                        ]
        for name in params_names:
            for line in console_output:
                p = r"LOG:\s+{}:\s*(.+)".format(name)
                m = re.match(p, line)
                if m:
                    matched = m.group(1)
                    cls.logging.info('Test Run Details: {}: {}'.format(name, matched))
                    gathered_details[name] = matched
                    break

        return gathered_details

    @classmethod
    def override_strip_barcode(cls, lot_number, strip_number=''):
        """
        This method sets the meter to override the barcode reported by a barcode read
        to enable simulation of a different lot being inserted
        """

        formed_cmd = "BCROVERRIDE {} {}".format(lot_number, strip_number)

        return cls.wait_for_serial_output(wait_for_value=OK_STATUS,
                                          timeout=5,
                                          test_step=False,
                                          wrapped_command=formed_cmd)

    def read_auditlog_file(self, timeout=20):
        """
        Send the command to print the audit log to the console and return the output
        @param timeout: timeout in seconds, bigger logs need more time
        @return: list of audit log lines
        """
        file_print_cmd = "file print auditlog\\audit.log"
        _serOut = self.wait_for_serial_output("RSP:{TYPE:file, STATUS:OK_STATUS",
                                              timeout=timeout,
                                              wrapped_command=file_print_cmd,
                                              verbose=False)

        audit_log_list = _serOut.replace("\r", "").split("\n")[:-1]
        return audit_log_list

    def find_str_in_audit_log_list(self, to_find, log, use_regexp=False):
        """
        Search backwards through log lines to find newest entry first
        @param to_find: str string or regexp to find in log
        @param log: list of log lines
        @param use_regexp: True treats to_find as a regexp, default False treats as string
        @return: match object (use_regexp is True) or str (user_regexp is False)
        """
        for (lineno, logline) in reversed(list(enumerate(log))):
            if use_regexp:
                match = re.search(to_find, logline)
                if match:
                    self.logging.info("Found regexp {} on audit log line {}".format(to_find, lineno + 1))
                    return match
            else:
                if to_find in logline:
                    self.logging.info("Found {} on audit log line {}".format(to_find, lineno + 1))
                    return logline
        self.logging.info("Could not find {} in audit log".format(to_find))
        return False

    def auditlog_checklist(self, checklist, expected=True, ordered=False, audit_log=None):
        """
        Check for various items that should or should not appear in the audit log
        @param checklist: list of (str, str): (message to check, error if check fails)
        @param expected: bool: True if messages in the checklist are expected to be present,
                               False if messages are expected not to be present.
        @param ordered: bool: default False, check for presence, not order
                              True: check that the checklist is in the log, in order. Checklist must be newest first.
        @param audit_log: optional list of str: Log lines to search.  If not provided, audit log will be retrieved.
        @return: None
        """
        self.logging.info("Check audit log checklist")
        if not audit_log:
            audit_log = self.read_auditlog_file()
        if len(audit_log) < 500:
            self.logging.info("AUDITLOG START\n{}\nAUDITLOG END".format(audit_log))

        if not ordered:
            for entry in checklist:
                if isinstance(entry, str):
                    msg_to_check = entry
                    error = "Did not find expected: {}".format(entry)
                else:
                    msg_to_check, error = entry
                line = self.find_str_in_audit_log_list(msg_to_check, audit_log)
                if expected:
                    assert line, error
                else:
                    assert not line, error
        else:
            checklist = list(checklist)
            msg_to_check, error = checklist.pop(0)
            for (lineno, logline) in reversed(list(enumerate(audit_log))):
                if msg_to_check in logline:
                    self.logging.info(
                        "Found ordered checklist item {} on line {} of audit log".format(msg_to_check, lineno + 1))
                    if checklist:
                        msg_to_check, error = checklist.pop(0)
                    else:
                        self.logging.info("Ordered audit log checklist complete")
                        return
            self.logging.info(
                "Reached start of audit log without finding {}, {} items remaining to be found".format(msg_to_check,
                                                                                                       len(checklist)))
            assert not checklist, error

    def execute_script_using_buff_upload(self, cmd_list, script_run_timeout=40, error="", clear_timestamps=True):

        """
        This method is for uploading and executing a sequence of V5 script commands
        through the standard V5 script runner and returns the log output of executed commands
        """

        self.wait_for_serial_output(wait_for_value=OK_STATUS,
                                    timeout=5,
                                    test_step=True,
                                    wrapped_command=SCRIPT_ABORT)

        self.wait_for_serial_output(wait_for_value=OK_STATUS,
                                    timeout=5,
                                    test_step=True,
                                    wrapped_command=SCRIPT_RESET)

        self.wait_for_serial_output(wait_for_value=OK_STATUS,
                                    timeout=5,
                                    test_step=True,
                                    wrapped_command=SCRIPT_BUF_CLR)

        if isinstance(cmd_list, str):
            cmd_list = cmd_list.strip().splitlines()

        for cmd in cmd_list:
            if not cmd:
                # Skip blanks
                continue
            cmpl_cmd = SCRIPT_APND + " " + cmd
            if ";" not in cmpl_cmd:
                cmpl_cmd += ";"
            self.wait_for_serial_output(wait_for_value=OK_STATUS,
                                        timeout=5,
                                        test_step=True,
                                        wrapped_command=cmpl_cmd)

        self.wait_for_serial_output(wait_for_value=OK_STATUS,
                                    timeout=5,
                                    test_step=True,
                                    wrapped_command=SCRIPT_PRINT)

        if error:
            output = self.wait_for_serial_output(wait_for_value=error,
                                                 timeout=script_run_timeout,
                                                 test_step=True,
                                                 wrapped_command=SCRIPT_RUN
                                                 )
        else:
            output = self.wait_for_serial_output(wait_for_value="XMSG_SCRIPT_COMPLETE",
                                                 timeout=script_run_timeout,
                                                 test_step=True,
                                                 wrapped_command=SCRIPT_RUN,
                                                 clear_timestamps=clear_timestamps
                                                 )

        return output

    def enable_piezo_logging(self):
        return self.wait_for_serial_output(
            wait_for_value=OK_STATUS,
            wrapped_command='INS FLLOG 16',
            test_step=False,
            timeout=5
        )

    def disable_piezo_logging(self):
        return self.wait_for_serial_output(
            wait_for_value=OK_STATUS,
            wrapped_command='INS FLLOG 0',
            test_step=False,
            timeout=5
        )

    def check_piezos_stay_still(self, log):
        piezo_voltages = {}
        matches = re.findall(REGEXP_PIEZO_VOLTAGE, log)
        check_count = 0
        for match in matches:
            piezo = int(match[0])
            voltage = float(match[1])
            if piezo in piezo_voltages:
                check_count += 1
                assert piezo_voltages[piezo] == voltage, \
                    "Voltage change on piezo {}, was {} now {}".format(piezo, piezo_voltages[piezo], voltage)
            else:
                piezo_voltages[piezo] = voltage
        self.logging.info("Checked {} voltages".format(check_count))

    def get_instrument_time(self):
        """
        Get the current instrument time
        @return: datetime (or None, if command fails to provide date in expected format)
        """
        log = self.wait_for_serial_output(OK_STATUS,
                                          wrapped_command="ins time"
                                          )
        match = re.search(REGEXP_TIME, log)
        if match:
            return [datetime.strptime(str(match.group(1)), GET_TIME_FORMAT)]
        else:
            return None

    def set_instrument_time(self, new_dt):
        """
        @param new_dt: datetime: time to set
        @return: log str
        """
        self.logging.info("Setting time to {}".format(new_dt))
        cmd = "ins time {}".format(datetime.strftime(new_dt, SET_TIME_FORMAT))
        log = self.wait_for_serial_output(OK_STATUS,
                                          wrapped_command=cmd
                                          )
        return log

    @staticmethod
    def console_datetime(s):
        """Given a console log datestamp, return a datetime"""
        return datetime.strptime(str(s).strip("[]"), ISO_DATE_FORMAT)

    @classmethod
    def extract_ramp_rate_from_timestamped_log(cls, log):
        """Given a timestamped log, pull the piezo ramp rate from it"""
        matches = list(PIEZO_LOG_REGEX_PATTERN.finditer(log))

        assert len(matches) >= 2, "Less than 2 ({}) piezo logs found for piezo movement".format(len(matches))

        start_time = cls.console_datetime(matches[0].group(1))
        end_time = cls.console_datetime(matches[-1].group(1))
        start_v = float(matches[0].group(2))
        end_v = float(matches[-1].group(2))

        rate = (end_v - start_v) / (end_time - start_time).total_seconds()
        return rate

    def add_audit_log_lines(self, count):
        return self.wait_for_serial_output(OK_STATUS,
                                           test_step=True,
                                           timeout=20 + int(0.005 * count),
                                           wrapped_command="AUDITLOG ADDENTRY {}".format(count))

    def purge_audit_log_lines(self):
        log = self.wait_for_serial_output(OK_STATUS,
                                          test_step=True,
                                          clear_timestamps=False,
                                          wrapped_command="AUDITLOG PURGE")
        match = re.search(REGEXP_AUDIT_PURGE_START, log)
        if match:
            start = self.console_datetime(match.group(1))
            match = re.search(REGEXP_AUDIT_PURGE_DONE, log)
            if match:
                end = self.console_datetime(match.group(1))
                return (end - start).total_seconds()
        assert False, "Could not match timestamps:::{}".format(log)

    def get_audit_log_count(self):
        log = self.wait_for_serial_output(OK_STATUS,
                                          test_step=True,
                                          wrapped_command="AUDITLOG GETENTRYCOUNT")
        match = re.search(AUDIT_COUNT_REGEXP, log)
        if match:
            return int(match.group(1))
        else:
            return None

    def get_settings(self):
        settings_dump_regexp = r"Settings (?P<setting>.*)\: (?P<value>.*)$"
        settings_dump = self.wait_for_serial_output(
            wait_for_value="RSP:{TYPE:SETTINGS, STATUS:OK_STATUS",
            wrapped_command="SETTINGS DUMP"
        )
        settings = {str(k): str(v) for k, v in re.findall(settings_dump_regexp, settings_dump, re.MULTILINE)}
        return settings

    @staticmethod
    def check_settings(settings, expected_settings, label=""):
        """
        Check if settings are correct
        @param settings: dict of current settings
        @param expected_settings: dict of expected settings
        @param label: str message to show if failing
        @return: None
        """
        for key, value in expected_settings.items():
            assert settings[key] == value, "Instrument {} settings incorrect".format(label)

    def get_stickies(self):
        """
        Get the values of the MCU stickies
        @return: dict key -> value
        """
        stickies_regexp = re.compile(r"(?P<setting>[A-Za-z_]+)= (?P<value>[0-9]+)[,}]", re.MULTILINE)
        stickies_dump = self.wait_for_serial_output(
            wait_for_value="RSP:{TYPE:MCU_STICKIES_PRINT, STATUS:OK_STATUS",
            wrapped_command="INS MCU_STICKIES_PRINT",
            error_condition="RSP:{TYPE:MCU_STICKIES_PRINT, STATUS:ERROR_CMD_NOT_FOUND"
        )
        if stickies_dump:
            stickies = {
                m.group("setting"): int(m.group("value"))
                for m in re.finditer(stickies_regexp, str(stickies_dump))
            }
            return stickies
        else:
            return None

    @nottest
    def get_tsn_of_next_test(self):
        """
        Return the Test Sequence Number (TSN) that will be used for the next test to be run
        @return: int: TSN
        """
        stickies = self.get_stickies()
        return stickies["stickyTestSequenceNumber"]

    @classmethod
    def settings_add_and_load(cls, settings_list):
        """
        For each item in the settings_list add and load
        @param settings_list: list of str, settings to add and load
        @return: str log
        """
        if isinstance(settings_list, dict):
            settings_list = ["{} {}".format(k, v) for k, v in settings_list.items()]
        log = ""
        for setting in settings_list:
            log += cls.wait_for_serial_output(
                wait_for_value=OK_STATUS,
                wrapped_command="SETTINGS ADD {}".format(setting)
            )
            log += cls.wait_for_serial_output(
                wait_for_value=OK_STATUS,
                wrapped_command="SETTINGS LOAD"
            )
        return log

    def get_results_tsn(self):
        """
        Get the test sequence number (TSN) of all the results on SD card
        @return: list of TSNs in results
        """
        results = self.wait_for_serial_output(OK_STATUS, wrapped_command="file dir results")
        result_files = [int(tsn) for tsn in re.findall(REGEXP_RESULTS_FILES, results)]
        return sorted(result_files)

    @classmethod
    def wake_screen(cls):
        """
        Tap the status bar to wake up instrument from low power mode
        @return: None
        """
        cls.touch_ui_object(framework.page_objects.shared_objects.status_bar)

    def check_lot_file_presence(self, lot_file_no, should_be_deleted=False):
        """
        Check if lot file lot_file_no is on Instrument.
        When should_be_deleted is False, raise error if not present
        When should_be_deleted is True, raise error if present
        @param lot_file_no: 7-char string of lot number
        @param should_be_deleted: boolean
        @return: None
        """
        if isinstance(lot_file_no, int):
            lot_file_no = '{:07d}'.format(lot_file_no)
        lot_list = self.wait_for_serial_output(wait_for_value="TYPE:file, STATUS:OK_STATUS",
                                               wrapped_command="file dir lot", test_step=False)
        if should_be_deleted:
            assert lot_file_no not in lot_list, "Lot file {} has incorrectly been found in lot dir".format(lot_file_no)
        else:
            assert lot_file_no + ".LCF" in lot_list, "Lot file {} LCF is missing from lot dir".format(lot_file_no)

    @classmethod
    def generate_lcf_bin_files(cls, file_path):
        """
        Generates binary files (.bin) from a given LCF file (.lct).and saves them
    in the same directory as the LCT file.

        Args:
            file_path (str): Relative path where the LCF file is located.

        Returns:
            tuple: A tuple containing the paths to the generated binary files:
                - header_bin_file (str): Path to the binary file containing header data.
                - content_bin_file (str): Path to the binary file containing content data.
        """
        cls.logging.info("File path: {}".format(file_path))
        lcf_file = cls.generate_lcf_file_path(file_path)
        cls.logging.info("LCF File: {}".format(lcf_file))
        content_bin_file = file_path.replace(".lct", "_file1.bin")
        header_bin_file = file_path.replace(".lct", "_file0.bin")
        cls.logging.info("Content file: {}\nHeader file: {}".format(content_bin_file, header_bin_file))
        byte_count = 37

        with open(lcf_file, 'rb') as infile:
            header_data = infile.read(byte_count - 1)
            infile.seek(byte_count - 1)
            content_data = infile.read()

        with open(cls.generate_lcf_file_path(content_bin_file), 'wb') as outfile:
            outfile.write(content_data)
        with open(cls.generate_lcf_file_path(header_bin_file), 'wb') as outfile:
            outfile.write(header_data)
        return header_bin_file, content_bin_file

    @classmethod
    def generate_lcf_file_path(cls, file_path, binaries=True):
        ws = os.environ.get('WORKSPACE') or os.environ.get('GITHUB_WORKSPACE')
        if ws:
            full_path = ws + '/framework/nfc/tag_files/'
        else:
            full_path = 'framework/nfc/tag_files/'

        if binaries:
            full_path += r'tag_binaries/'

        if full_path not in file_path:
            return full_path + file_path
        else:
            return file_path

    @classmethod
    def overwrite_template_file(cls, file0, file1, template_file='valid_lot_mod_tag_1000243.txt'):

        tag_data_path_file = cls.generate_lcf_file_path(template_file, binaries=False)

        overwrite_file = False
        file_content = []

        if not os.path.isfile(tag_data_path_file):
            msg = 'The file path supplied is not a valid file'
            cls.logging.error(msg)

        else:
            with open(tag_data_path_file, "r") as f:
                content = f.readlines()

                for line in content:
                    if '#' in line:
                        file_content.append(line)
                    elif len(line) == 0:
                        file_content.append(' ')
                    elif line.startswith('0'):
                        line = line.split('/')
                        mode = line[0]
                        new_line = mode + '/' + file0
                        file_content.append(new_line)
                    elif line.startswith('1'):
                        line = line.split('/')
                        mode = line[0]
                        new_line = mode + '/' + file1
                        file_content.append(new_line)

            with open(tag_data_path_file, "w") as f:
                for item in file_content:
                    f.write(item)
                    f.write("\n")
            overwrite_file = True

        return overwrite_file

    @classmethod
    def overwrite_and_program_new_lot_file(cls, file0=None, file1=None, tag_data_file='valid_lot_mod_tag_1000243.txt',
                                           lct_file_path=None):
        """
            Overwrites template files with binary data and programs a new lot file with NFC tag data.

            Args: file0 (str, optional): Path to the binary file containing header data. file1 (str, optional): Path
            to the binary file containing content data. tag_data_file (str, optional): Name of the file containing
            NFC tag data. Default is 'valid_lot_mod_tag_1000243.txt'. lct_file_path (str, optional): Relative path to
            the .lct file where the LCF file is located. If provided, generates binary files from this LCF file.

            Returns:
                bool: True if setup of NFC tag is successful, False otherwise.

            AssertionError: If an error occurs during overwriting the template file or if invalid combinations
                        of input arguments are provided.

            Notes:
                If `lct_file_path` is provided and `file0` and `file1` are not, this method
                will generate the binary files from the LCF file before proceeding to overwrite and
                program the new lot file on to tag.

                If both `file0` and `file1` are provided along with `lct_file_path`,
                `file0` and `file1` will be used directly without generating new binary files to overwrite and
                program the new lot file on to tag
            """

        assert not (file0 and not file1), "Invalid combination: file0 is provided without file1."
        assert not (file1 and not file0), "Invalid combination: file1 is provided without file0."

        if file0 is None and file1 is None and lct_file_path:
            lct_file_path = lct_file_path.replace("framework/nfc/tag_files/tag_binaries/", "")
            file0, file1 = cls.generate_lcf_bin_files(lct_file_path)

            result = cls.overwrite_template_file(file0, file1, tag_data_file)

        else:
            result = cls.overwrite_template_file(file0, file1, tag_data_file)

        assert result, "Error during overwriting template file."

        result = cls.setup_nfc_tag(tag_data_file)
        return result

    @classmethod
    def check_build_type(cls, required_build_type):
        """
        To be used in setup_class. Check which build we are running on and assert if incorrect
        @param required_build_type: str : "Release-CI" | "Debug" build version to check for
        @return: None
        """
        assert required_build_type in cls.uut_meta['software_version'], \
            "This test must run on build type {}".format(required_build_type)

    @classmethod
    def log_start(cls, test_summary, required_build_type=None):
        """
        Log the start of a test run, and optionally check if Release-CI software is under test as
        some tests must have POST run.
        @param test_summary: str: Test name for logging
        @param required_build_type: Optional str : defaults to no check, if set will abort test if not
                                                   on specified build: "Release-CI" | "Debug"
        @return: None
        """
        cls.testId = test_summary
        cls.logging.info(TEST_START + cls.testId)
        if required_build_type:
            cls.check_build_type(required_build_type)

    @classmethod
    def log_complete(cls):
        cls.logging.info(TEST_COMPLETE + cls.testId)

    @classmethod
    def get_time_of_log_line(cls, log, text_to_find):
        """
        Return the time of a console log message as a datetime object.
        @param log: str: log which contains the line of interest.
        @param text_to_find: str: String to identify the log line to get the timestamp from.
        @return: datetime: date and time of the log line.
        """
        log_list = log.splitlines()
        for line in log_list:
            if text_to_find in line:
                cls.logging.info("*** Found line of interest: {}".format(line))
                match = re.search(REGEXP_TIMESTAMP, line)
                timestamp = match.group(0)
                return cls.console_datetime(timestamp)
        return None

    # Screenshot stuff

    @staticmethod
    def get_rgb_tuples_from_string(text_string: str) -> list:
        """
        Finds all #rrggbb hex color codes in a string
        and returns them as a list of (R, G, B) tuples.

        Args:
            text_string: The input string to search.

        Returns:
            A list of (R, G, B) integer tuples.
        """

        # Use regex to find all 6-digit hex codes, case-insensitive
        # This returns a list of strings, e.g., ['#ff0066', '#CC0033']
        hex_codes = re.findall(r'#[ 0-9a-fA-F]{6}', text_string)

        # Use a list comprehension to convert each hex code string
        # to an (R, G, B) tuple
        rgb_list = []
        for code in hex_codes:
            # 1. Slice the string to remove the '#'
            hex_val = code[1:]

            # 2. Convert the 6-char hex string to a 3-byte object
            rgb_bytes = bytes.fromhex(hex_val)

            # 3. Convert the bytes object to a tuple of integers
            #    e.g., b'\xff\x00\x66' -> (255, 0, 102)
            rgb_list.append(tuple(rgb_bytes))

        return rgb_list

    @staticmethod
    def create_pixel_dict(pixel_list: list, ax: int, ay: int, bx: int, by: int) -> dict:
        """
        Converts a 1D list of pixels from a bounding box
        into a 2D nested dictionary keyed by [x][y].

        Args:
            pixel_list: A 1D list of (R, G, B) int tuples.
            ax:
            ay: The (x, y) coordinates of the top left corner of the box.
            bx:
            by: The (x, y) coordinates of the (bottom right) opposite corner.

        Returns:
            A nested dictionary where keys are [x][y] and
            values are the corresponding (R, G, B) tuples.

        Raises:
            ValueError: If the number of pixels in the list does
                        not match the area of the bounding box.
        """

        # Use defaultdict to automatically create the inner dictionary
        pixel_dict = collections.defaultdict(dict)
        pixel_iter = iter(pixel_list)  # Create an iterator

        # Find the min/max coordinates to handle any corner order
        min_x = min(ax, bx)
        max_x = max(ax, bx)
        min_y = min(ay, by)
        max_y = max(ay, by)

        try:
            # Take each pixel from the iterator and assign to the correct (x, y) in dictionary
            for y in range(min_y, max_y + 1):
                for x in range(min_x, max_x + 1):
                    # Assign to the nested dictionary: dict[x][y]
                    pixel_dict[x][y] = next(pixel_iter)

        except StopIteration:
            # This error means the list ran out of pixels
            box_area = (max_x - min_x + 1) * (max_y - min_y + 1)
            raise ValueError(
                f"Pixel list (length {len(pixel_list)}) is shorter than "
                f"the bounding box area ({box_area})."
            )

        try:
            # Handle if there were too many pixels in the list
            next(pixel_iter)
            box_area = (max_x - min_x + 1) * (max_y - min_y + 1)
            raise ValueError(
                f"Pixel list (length {len(pixel_list)}) is longer than "
                f"the bounding box area ({box_area})."
            )
        except StopIteration:
            # This is the "good" case: the iterator is empty when expected.
            pass

            # Convert the defaultdict back to a regular dict for the final output
        return dict(pixel_dict)

    @staticmethod
    def group_contiguous_numbers(numbers: list) -> list:
        """
        Groups a list of integers into (start, end) tuples
        representing contiguous ranges.

        Args:
            numbers: A list of integers (e.g., [102, 103, 106]).

        Returns:
            A list of (start, end) tuples for each contiguous range.
            e.g., [(102, 103), (106, 106)]
        """

        if not numbers:
            return []

        # Sort the list and remove duplicates to
        # properly find contiguous ranges.
        sorted_numbers = sorted(list(set(numbers)))

        results = []
        range_start = sorted_numbers[0]
        previous_num = sorted_numbers[0]

        # Iterate from the second number
        for current_num in sorted_numbers[1:]:
            if current_num == previous_num + 1:
                # This number is part of the current range
                previous_num = current_num
            else:
                # The range is broken. Save the previous range.
                results.append((range_start, previous_num))

                # Start a new range.
                range_start = current_num
                previous_num = current_num

        # After the loop, add the final range
        results.append((range_start, previous_num))

        return results

    @classmethod
    def send_framebuffer_command(cls, ax, ay, bx, by):
        """
        Send DEV READ_FRAMEBUFFER command to get pixels in a bounding box.
        Args:
            ax: X coordinate of one corner of the box
            ay: Y coordinate of one corner of the box
            bx: X coordinate of the opposite corner of the box
            by: Y coordinate of the opposite corner of the box
        Returns:
            The log output from the command.
        """
        return cls.wait_for_serial_output("RSP:{TYPE:DEV, STATUS:OK_STATUS, PAYLOAD:{}}",
                                          test_step=True,
                                          wrapped_command=f"DEV READ_FRAMEBUFFER {ax} {ay} {bx} {by}")

    @classmethod
    def get_pixels(cls, ax, ay, bx, by):
        """
        Get pixels in a bounding box as a nested dictionary.

        NB Screen grab does not handle animations, so avoid using this during animations, especially
        screen transitions: wait for the new screen log message first, or you may get a half-updated image.

        Args:
            ax: X coordinate of one corner of the box
            ay: Y coordinate of one corner of the box
            bx: X coordinate of the opposite corner of the box
            by: Y coordinate of the opposite corner of the box
        Returns:
            A nested dictionary of pixels keyed by [x][y] with (R, G, B) tuples as values.
        """
        log = cls.send_framebuffer_command(ax, ay, bx, by)
        pix_list = cls.get_rgb_tuples_from_string(log)
        return cls.create_pixel_dict(pix_list, ax, ay, bx, by)

    @staticmethod
    def rgb_dict_to_image(data_dict):
        # 1. Create a 2D list of the RGB tuples
        rows = sorted(data_dict.keys())
        grid = [[data_dict[r][c] for c in sorted(data_dict[r].keys())] for r in rows]

        # 2. Convert to a NumPy array
        rgb_array = np.transpose(np.array(grid, dtype=np.uint8), axes=(1, 0, 2))

        return Image.fromarray(rgb_array, mode='RGB')

    def autodetect_modal_buttons(self,
                                 right_column_x=454,
                                 left_column_x=25):
        """
        Auto-detect modal buttons by scanning vertical columns of pixels.
        Args:
            right_column_x: X coordinate of the right button column
            left_column_x: X coordinate of the left button column
        Returns:
            A dictionary with detected buttons as UIObjects, e.g.:
            {
                "right": UIObject(...),
                "left": UIObject(...),
                "banner": "red" or "yellow" or None
            }
            If multiple vertical buttons are detected, returns a list of UIObjects instead.
        """
        # Scan for left and right buttons
        buttons = {}
        for side, column, offset in [("right", right_column_x, -2),
                                     ("left", left_column_x, 2)]:
            ys = self.modal_vertical_scan(column)
            if isinstance(ys, tuple):
                top, bottom, banner = ys
                self.logging.info(f"Auto-detected {side} modal button at Y={top} to Y={bottom} and {banner} banner")
                if banner:
                    buttons["banner"] = banner
                buttons[side] = UIObject(
                    ((column + offset, top),
                     (0, bottom - top))
                )
            elif isinstance(ys, list):
                # For vertical buttons we can return, straight away, a list of UIObjects
                self.logging.info(f"Auto-detected {ys} vertical modal buttons")
                return [UIObject(
                    (column + offset, top),
                    (0, bottom - top)
                ) for top, bottom in ys]
        return buttons

    def modal_vertical_scan(
            self,
            column,
            scan_start_y=200,
            scan_end_y=700,
            modal_button_border_colour=MODAL_BUTTON_BORDER_COLOUR,
            modal_button_area_horizontal_line_colour=MODAL_BUTTON_AREA_HORIZONTAL_LINE_COLOUR
    ):
        """
        Scan a vertical column of pixels to find modal buttons.
        Args:
            column: X coordinate of the column to scan
            scan_start_y: Y coordinate to start scanning from (inclusive)
            scan_end_y: Y coordinate to end scanning at (inclusive)
            modal_button_border_colour: RGB tuple for button border color
            modal_button_area_horizontal_line_colour: RGB tuple for separator line color
        Returns:
            A tuple (button_top, button_bottom, banner_colour) if buttons found,
            where button_top and button_bottom are Y coordinates of the button edges,
            and banner_colour is "red", "yellow", or None based on banner color.
            If multiple vertical buttons are detected, returns a list of (top, bottom) tuples.
            Returns None if no buttons are found.
        """
        scan = self.get_pixels(column, scan_start_y, column, scan_end_y)
        scan_column = scan[column]
        red = any(pix == MODAL_RED_BANNER_COLOR for pix in scan_column.values())
        yellow = any(pix == MODAL_YELLOW_BANNER_COLOR for pix in scan_column.values())
        if red:
            banner_colour = "red"
        elif yellow:
            banner_colour = "yellow"
        else:
            banner_colour = None
        separators = [y for y, pix in scan_column.items() if pix == modal_button_area_horizontal_line_colour]
        if len(separators) == 0:
            self.logging.info("Could not find button separator line in modal dialog")
            return None
        else:
            separator_y = separators[-1]
            button_edges = [y for y, pix in scan_column.items() if
                            y > separator_y and pix == modal_button_border_colour]
            groups = self.group_contiguous_numbers(button_edges)
            if len(groups) == 0:
                self.logging.info("Could not find any modal buttons in dialog")
                return None
            elif len(groups) > 1:
                self.logging.info("Found more than 1 vertical modal buttons in dialog")
                if groups[0][1] == groups[0][0] + 1:
                    # If the first group is only 1 pixel high, it's probably the top border of vertical buttons,
                    # rather than the side.
                    # The vertical buttons have their RHS in a different column (455 vs 454)
                    # Therefore we have to pair these up instead of having contiguous runs of the border colour
                    firsts = [g[0] for g in groups]
                    evens = firsts[::2]
                    odds = firsts[1::2]
                    return list(zip(evens, odds))
                else:
                    return groups
            else:
                button_top = groups[0][0]
                button_bottom = groups[0][1]
                return button_top, button_bottom, banner_colour

    def screenshot_to_log(self, y_start=0, height=854, max_slice_height=10, ax=0, bx=479, title=""):
        """
        Capture a screenshot in slices to the log. log_to_png.py can convert to PNG.
        Args:
            y_start: Y coordinate to start capture from
            height: Total height of screenshot to capture
            max_slice_height: Maximum height of each slice to capture
            ax: Left X coordinate of screenshot
            bx: Right X coordinate of screenshot
            title: str: Title to include in log for this screenshot, for easier identification in log_to_png output

        Returns:
            None
        """
        self.logging.info(f"{START_SCREENSHOT} {title}")
        y_remaining = height
        y_current = y_start
        while y_remaining > 0:
            slice_height = min(y_remaining, max_slice_height)
            self.send_framebuffer_command(ax, y_current, bx, y_current + slice_height - 1)
            y_current += slice_height
            y_remaining -= slice_height
            self.logging.info(f"Captured screenshot slice up to Y={y_current} remaining: {y_remaining}")
        self.logging.info(f"{END_SCREENSHOT} {title}")

    @classmethod
    def delete_lot_files(cls):
        lot_list = cls.wait_for_serial_output(wait_for_value="TYPE:file, STATUS:OK_STATUS",
                                              wrapped_command="file dir lot", test_step=False)
        lot_files = re.findall(r"(\d+\.L..)", lot_list)
        for f in lot_files:
            cls.delete_file(f"lot/{f}")

    def force_logout(self, wait_for_login_screen=True):
        """
        Force a logout using the DEV LOGOUT command, and wait for the login screen if specified
            @param wait_for_login_screen: If true (default), wait for the login screen to appear after logout.
            @return: None
        """
        self.sleep(1)  # Short sleep to ensure any screen transitions have completed before logout
        self.wait_for_serial_output(OK_STATUS, wrapped_command="DEV LOGOUT", test_step=True)
        if wait_for_login_screen:
            self.wait_for_serial_output(LOGIN_SCREEN, test_step=True)

    def get_screen_stack(self, expect=None):
        """
        Get the current screen stack using DEV CURRENTSCREEN, and optionally check that the top screen is as expected.
        Values on the stack are the names from the firmware internal representation, see:
            8256_pociMcu_f7_compatible/8256_9536_pociFirmware/code/src/gui/generated/gui_specifications.c
        Easiest way to get expected values is to run the test manually then send DEV CURRENTSCREEN to see log output.
            @param expect: If specified, check that the top screen on the stack matches this value.
                           If None (default), do not check the top screen.
            @return: list of screens on the stack, with the top screen first
        """
        log = self.wait_for_serial_output(OK_STATUS, wrapped_command="DEV CURRENTSCREEN", test_step=True)
        # findall returns matches in the order they appear in the string
        stack = re.findall(r"=\s*(\w+),", log)
        if expect:
            assert stack[0] == expect, "Expected to be on screen {}, but was on {}".format(expect, stack[0])
        return stack
