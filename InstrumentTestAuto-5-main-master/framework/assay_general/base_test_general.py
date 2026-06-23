"""
Created on 12 Jul 2018

@author: jgf
"""
from __future__ import absolute_import

import csv
import os
import re
import time
from datetime import datetime
from typing import Optional, List

import numpy as np
import packaging.version

from framework.GPIO.debug_ctrl import DebugPiGPIO
from framework.GPIO.gpio_constants import LED_LOOKUP
from framework.GPIO.strip_ctrl import StripCtrl
from framework.application import application
from framework.application.constants import TPROGRESS
from framework.assay_general.Lot_File import LotFileFromDevice
from framework.assay_general.TR_List import TestResultList
from framework.assay_general.constants import (
    ADD_SAMPLE_INDICATOR, ANIM_MED_WAIT, ANIM_MIN_WAIT,
    CLOSE_DOOR_INDICATOR, DOOR_CLOSED_ACK,
    FINISH_TEST_SAVE_AND_UPLOAD, FMOV_ERROR_038_FIRST_MOV, GENERAL_USER_PWD, HEAD_HOMED_ACK,
    HEATER_MONITOR_COMMAND_COMPLETE, HOME_SCREEN_INDICATOR, INSERT_STRIP_SCREEN, LOT_DIRECTORY,
    LOT_FILE_ONE, PATIENT_DETAIL_SCREEN, QC_MENU_SCREEN, SCH_STATE_IDLE,
    STRIP_REMOVED_ACK, TEST_RESULT_SCREEN, TEST_RUN_READY,
    XMSG_BARCODE_MISREAD, XMSG_COMMAND_COMPLETE, FMIX_COMMAND_COMPLETE, SETTINGS_SCREEN, ADMIN_PWD, LOT_FILE,
    MEAS_STATE_IDLE, TEST_MANAGEMENT_GUI, ASSAY_LIST_GUI, ASSAY_UNITS_GUI,
    SCRIPT_COMPLETE, TEST_SAVE_AND_UPLOAD, NUMBER_FORMAT_GUI,
    ERROR_INVALID_SAMPLE, FILE_STATUS_OK_INDICATOR, QC_LOT_NUMBER_SCREEN, SCRIPT_RUNNER_ERROR)
from framework.immuno.immuno_calculations import TestQOSCalculations
from framework.immuno.immuno_constants import ERROR, ERROR_LOTFILE_CAL_CURVE_OUT_OF_RANGE, \
    ERROR_THRESHOLD_RANGE_SENSITIVITY_MAX_DIFF_EXCEEDED
from framework.inr.inr_constants import (
    EDGE_DETECT_ERROR_CONTITIONS, LED_AS_OFF_VALUE, LED_AS_WHITE_VALUE,
    SCDLS_STATUS_OK, SERIAL_TIMEOUT_SEC, SPTM_STATUS_OK
)
from framework.config.ui_strings import UI_STRINGS
from framework.page_objects.quality_control import qc_level_2
from framework.test.base_constants import USERNAME_ADMIN, SPECTRO_CALIBRATION_KEYS, OK_STATUS, \
    SPECTRO_STANDARD_CALIBRATION, ASSERTION_ERROR, GUI_MODAL, TestType
from framework.test.nottest import nottest
from framework.test.test import BaseTestCase

if BaseTestCase.include_system_test():
    # noinspection PyUnresolvedReferences
    from system_tools.zeromq.cypress_client import request_cypress_tst  # pylint: disable=import-error

BLOOD_IN_CHANNEL_VALUE = 23
MINIMAL_PAUSE = 1.5
KEY_PRESS_WAIT = ANIM_MIN_WAIT / 3
# <100> <7-digit lot number> <00> <3-digit test type> <1 digit QC level>.
QC_LOW_LOT_NUMBER = "1001000243000022"
QC_LOW_LOT_NUMBER_DDIMER = "1001000243000032"

WAIT_FOR_CONNECT_RESULT_UPLOAD_SECS = 90
MAX_OFFLOAD_ATTEMPTS = 5
TEST_RUN_ERRORS = (
    ERROR_LOTFILE_CAL_CURVE_OUT_OF_RANGE,
    ERROR_INVALID_SAMPLE,
    ERROR_THRESHOLD_RANGE_SENSITIVITY_MAX_DIFF_EXCEEDED)
RE_DIGIVALS = r"LOG: Chan (\d), DigiVal (\d+)"
RE_POINT_VOLTAGES = r"LOG: Chan (\d), Point (\d), Volts ([0-9.]+)"
NO_OF_CHANNELS = 4
NO_OF_POINTS = 5
DIGIPOT_VAL = "digival"


# Channel Bladder Events are A1 / B2 /A3 / B4 ... need to alternate the A/B as well
def bladder_down_event(c_id):
    return "NAME:XMSG_EC_{}{}_BLDR_DOWN".format(chr(ord("A") + (c_id % 2)), (c_id + 1))


def bladder_up_event(c_id):
    return "NAME:XMSG_EC_{}{}_BLDR_UP".format(chr(ord("A") + (c_id % 2)), (c_id + 1))


class BaseTestGeneral(BaseTestCase):
    TQOSC = TestQOSCalculations()
    strip = StripCtrl()
    patient_id: Optional[str]
    first_name: Optional[str]
    last_name: Optional[str]
    bladder_down_state: List[bool]

    def setup(self):
        self.patient_id = None
        self.first_name = None
        self.last_name = None
        self.bladder_down_state = [False, False, False, False]
        super(BaseTestGeneral, self).setup()
        self._clear_bladder_down_all_channels(bladder_up_delay=0.0)
        self._set_default_fsp_mappings()

    @classmethod
    def setup_class(cls, nfc_tag='', nfc_fail_hard=False, assay='inr', disable_spectro_cal_init=False):
        """
        Default setup for General test class.
        * Populates pin assignment table for electronic strip with default mapping for the provided assay
        * Runs parent class setup_class()
        * Deletes the default lot file (1000243.LCF at time of writing)
        @param nfc_tag: str: File name of the lot file template for the lot file to be programmed
        @param nfc_fail_hard: bool: True if test should fail if NFC tag programming fails
        @param assay: str: Test strip type that the electronic strip should simulate
        @return: str: Serial output from when the instrument is initialising
        """
        cls.strip.configure(assay)
        cls.strip.cleanup()

        startup_log = super(BaseTestGeneral, cls).setup_class(nfc_tag, nfc_fail_hard,
                                                              disable_spectro_cal_init=disable_spectro_cal_init)
        cls.delete_file(LOT_FILE_ONE)
        return startup_log

    @classmethod
    def teardown_class(cls, format_sd=True):
        cls.strip.cleanup()
        super(BaseTestGeneral, cls).teardown_class(format_sd=format_sd)

    @staticmethod
    def bladder_id(c_id):
        """
        @param c_id: int channel ID (0-3)
        @return: str: channel string
        """
        return "CH{}_BLADDER".format(c_id + 1)

    # Should consider moving all cypress stuff to a cypress BaseTest class, or a fixture
    def verify_result_offload_to_connect(self):
        connect_offload_confirmed = False
        tries = 0

        # initial wait for offload to connect
        self.sleep(WAIT_FOR_CONNECT_RESULT_UPLOAD_SECS)

        # check offload occurred and retry if necessary
        while not connect_offload_confirmed and tries < MAX_OFFLOAD_ATTEMPTS:
            instrument_result_json_str = self.get_test_results_as_json_str()
            connect_offload_confirmed = request_cypress_tst(r"system_tests_cypress/test_results.spec.js",
                                                            instrument_result_json_str)
            self.logging.info("connect_status:" + str(connect_offload_confirmed))
            self.sleep(WAIT_FOR_CONNECT_RESULT_UPLOAD_SECS)
            tries = tries + 1
        self.logging.info("Verify Result Offload. Tries:" + str(tries))

        return connect_offload_confirmed

    @classmethod
    def _concatenate_logs(cls, logs):
        """
        Take a list of returns from wait_for_serial calls and add them together if they're not None or False
        Method required as wait_for_serial_output method returns varying types: str, bytearray, False or None
            :param list logs: list of str|bytearray|False|None serial log values
            :return str: a log containing all the provided logs that have values
        """
        whole_log = str()
        for log in logs:
            whole_log += log if isinstance(log, str) else ""
        return whole_log

    def _set_bladder_down(self, channel):
        self.strip.set_bladder_down(self.bladder_id(channel))
        self.bladder_down_state[channel] = True

    def _clear_bladder_down(self, channel):
        self.strip.clear_bladder_down(self.bladder_id(channel))
        self.bladder_down_state[channel] = False

    def _clear_bladder_down_all_channels(self, bladder_up_delay=4.0):
        if bladder_up_delay > 0.0:
            self.sleep(bladder_up_delay)
        for channel in range(4):
            self.strip.clear_bladder_down(self.bladder_id(channel))
            self.bladder_down_state[channel] = False

    def _set_and_clear_bladder_down(self, channels, set_flag=True, clear_flag=True, test_step=False,
                                    bladder_down_delay=4.0, bladder_up_delay=4.0):

        """
        Since there may have been a BLDR_DWN or BLDR_UP notification before the last command,
        and it may still be in the buffer. Clear the buffer up to the start of the last command.
        """
        if BaseTestCase.last_serial_data is not None:
            str_last_serial_data = str(BaseTestCase.last_serial_data)
            fmov_idx = str_last_serial_data.rfind("FMOV")
            fliftup_idx = str_last_serial_data.rfind("FLIFTUP")
            if fmov_idx > 0 or fliftup_idx > 0:
                idx = str_last_serial_data[:max([fmov_idx, fliftup_idx])].rfind("\n")
                if idx > 0:
                    BaseTestCase.last_serial_data = str_last_serial_data[idx:]

        log_buffer = ""

        if set_flag:
            # if any of the requested channels are not down already
            if any([not self.bladder_down_state[i] for i in channels]):
                if bladder_down_delay > 0.0:
                    self.sleep(bladder_down_delay)
                [self._set_bladder_down(i) for i in channels if not self.bladder_down_state[i]]

            for channel in channels:
                if self.bladder_down_state[channel]:
                    if bladder_down_event(channel) not in log_buffer:
                        lb = self.wait_for_serial_output(bladder_down_event(channel), test_step=test_step)
                        if lb != ' ':
                            log_buffer += lb

        if clear_flag:
            # if any of the requested channels are currently down
            if any([self.bladder_down_state[i] for i in channels]):
                if bladder_up_delay > 0.0:
                    self.sleep(bladder_up_delay)
                [self._clear_bladder_down(i) for i in channels if self.bladder_down_state[i]]

            for channel in channels:
                if not self.bladder_down_state[channel]:
                    if bladder_up_event(channel) not in log_buffer:
                        lb = self.wait_for_serial_output(bladder_up_event(channel), test_step=test_step)
                        if lb != ' ':
                            log_buffer += lb

        if FMIX_COMMAND_COMPLETE not in log_buffer:
            lb = self.wait_for_serial_output(FMIX_COMMAND_COMPLETE, test_step=test_step,
                                             error_condition="NAME:XMSG_COMMAND_FAILED")
            if lb and (lb != ' '):
                log_buffer += lb

        return log_buffer

    def _handle_pv_cmd(self, channels):
        log_buffer = ""

        for channel in channels:

            if not self.bladder_down_state[channel]:
                # Clear the last_serial_data, so that we wait for the response to the following command
                self.last_serial_data = None
                log_buffer += self.wait_for_serial_output(XMSG_COMMAND_COMPLETE,
                                                          test_step=True,
                                                          wrapped_command=self.strip.set_bladder_down(
                                                              self.bladder_id(channel)))
                self.bladder_down_state[channel] = True

        return log_buffer

    @staticmethod
    def _extract_channel_list_from_mask(mask, base=0):
        """ Given an integer <mask> , receive a list of corresponding channels.

        <mask> must be an int between 0 and 2**CHANNEL_COUNT

        By default, the channel count is zero-based (first channel is zero, last channel is 3)
        Set base=1 to use a base-1 counting (first channel is 1, last channel is 4)
        """
        assert base in [0, 1], "_extract_channel_list_from_mask:: Invalid base ({}) given".format(base)
        number_of_channels = 4
        try:
            channel_mask = int(mask)
        except ValueError:
            assert False, "_extract_channel_list_from_mask:: Invalid Channel Mask ({}) received".format(mask)

        assert 0 < channel_mask < 2 ** number_of_channels, (
            "_extract_channel_list_from_mask:: Invalid Channel Mask ({}) received".format(mask))

        channel_list = [x + base for x in range(number_of_channels) if (channel_mask & 2 ** x) > 0]
        return channel_list

    def _set_default_fsp_mappings(self):
        self.fsp_mappings = {1: [0], 2: [1], 3: [2], 4: [3]}

    def _clear_all_fsp_mappings(self):
        self.fsp_mappings = {}

    def _set_fsp_mapping(self, channel, piezo_flags):
        piezo_flags = int(piezo_flags)
        channel = int(channel)
        assert 0 < piezo_flags < 16, "Piezo Flags ({}) are outside valid parameters".format(piezo_flags)
        assert 0 < channel < 5, "Fluidic channel ({}) is outside valid parameters".format(piezo_flags)
        assert channel not in self.fsp_mappings, "_set_fsp_mapping: Channel ({}) already assigned".format(channel)

        fsp_mapping = self._extract_channel_list_from_mask(piezo_flags)

        errmsg = "_set_fsp_mapping: Piezo {} is already assigned in mapping {}"
        for existing_mapping in self.fsp_mappings:
            for piezo in fsp_mapping:
                assert piezo not in self.fsp_mappings[existing_mapping], errmsg.format(piezo, existing_mapping)

        self.fsp_mappings[channel] = fsp_mapping

    # noinspection PyTypeChecker
    @staticmethod
    def _strip_serial_output_back_to_last_occurrence(buf, pattern=XMSG_COMMAND_COMPLETE):
        """ Return the input buffer stripped back to the last occurrence of
             - the input pattern
             - any of the given patterns
            excluding the last line with the input pattern present.
            
            buf:     The input buffer
            pattern: The input pattern which marks the end of the processed data
        """

        def pattern_is_in_data_line(data_line, pat):
            for p in pat:
                if p in data_line:
                    return True

            return False

        ser_data = buf.split("\n")
        ser_data.reverse()

        unprocessed_data = []
        processed_data = []

        if (not isinstance(pattern, list)) and (not isinstance(pattern, tuple)):
            pattern = [pattern]

        found = False
        for sd in ser_data:
            if found:
                processed_data.append(str(sd))
                continue

            if pattern_is_in_data_line(sd, pattern):
                found = True
                processed_data.append(str(sd))
            else:
                unprocessed_data.append(str(sd))

        processed_data.reverse()
        pd = "\n".join(processed_data)
        upd = None

        if len(unprocessed_data) > 0:
            unprocessed_data.reverse()
            upd = "\n".join(unprocessed_data)

        return pd, upd

    def get_fsp_mapped_channel_list(self, mask, base=0):
        assert len(self.fsp_mappings) > 0, "Fluidics Mappings have been cleared but not set"
        return self._extract_channel_list_from_mask(mask, base=base)

    def get_fsp_raw_channels(self, mask, base=0):
        channel_list = self.get_fsp_mapped_channel_list(mask, base=base)
        raw_channels = []
        for channel in channel_list:
            assert channel in self.fsp_mappings, "Desired Channel ({}) is not setup in the Fluidics Mappings".format(
                channel)
            raw_channels.extend(self.fsp_mappings[channel])

        return raw_channels

    def _handle_move_home_pattern(self, re_search_result, _dummy):
        self.logging.info("FMOV_{}_HOME_PATTERN".format(re_search_result.group(1)))

        mapped_channels = self.get_fsp_raw_channels(re_search_result.group(1), base=1)
        for channel in mapped_channels:
            self._clear_bladder_down(channel)

    def _handle_move_position_pattern(self, re_search_result, cmd_id):
        self.logging.info("FMOV_{}_POSITION{}_PATTERN".format(re_search_result.group(1), cmd_id + 2))

        channel_list = self.get_fsp_mapped_channel_list(re_search_result.group(1), base=1)
        self.sleep(0.5)
        # Simulate movement to target position two - Fluid is at first contact.
        for channel in channel_list:
            self.strip.set_fluid_channel_and_position(channel, cmd_id)

    # noinspection PyTypeChecker
    def _handle_bladder_down_pattern(self, re_search_result, log_buffer):
        self.logging.info("FMOV_{}_BLADDER_DOWN_PATTERN".format(re_search_result.group(1)))

        mapped_channels = self.get_fsp_raw_channels(re_search_result.group(1), base=1)
        lb = self._set_and_clear_bladder_down(mapped_channels, clear_flag=False, bladder_down_delay=0.75)

        pat = [FMIX_COMMAND_COMPLETE, "NAME:XMSG_COMMAND_FAILED"]
        pat.extend([bladder_down_event(y) for y in mapped_channels])
        pd, lb = self._strip_serial_output_back_to_last_occurrence(lb, pat)
        log_buffer += "\n" + pd

        return log_buffer, lb

    def _handle_fliftup_pattern(self, re_search_result, log_buffer):
        self.logging.info("FLIFTUP_{}_PATTERN".format(re_search_result.group(1)))

        mapped_channels = self.get_fsp_raw_channels(re_search_result.group(1), base=1)
        lb = self._set_and_clear_bladder_down(mapped_channels, bladder_down_delay=0.0)

        pat = [FMIX_COMMAND_COMPLETE, "NAME:XMSG_COMMAND_FAILED"]
        pat.extend([x(y) for x in [bladder_down_event, bladder_up_event] for y in mapped_channels])
        pd, lb = self._strip_serial_output_back_to_last_occurrence(lb, pat)
        log_buffer += "\n" + pd

        return log_buffer, lb

    def _handle_pv_pattern(self, re_search_result, log_buffer):
        self.logging.info("PV_{}_PATTERN".format(re_search_result.group(1)))
        channel_list = self._extract_channel_list_from_mask(re_search_result.group(1))
        lb = self._handle_pv_cmd(channel_list)
        pd, lb = self._strip_serial_output_back_to_last_occurrence(lb, XMSG_COMMAND_COMPLETE)
        log_buffer += "\n" + pd

        return log_buffer, lb

    def simulate_strip_movements_until_log_event(self, wait_for_value, wait_timeout_secs, initial_command=None,
                                                 test_step=False):

        def _handle_re_pattern_match(re_search_str, log, log2, call_back, param1):
            re_search_result = re_search_str.search(log)
            if re_search_result:
                return call_back(re_search_result, param1)

            return log, log2

        pv_mask_pattern = re.compile(r'.*SCR.*?PV\s(\d{1,2})\s.*')

        fmov_mask_home_pattern = re.compile(r'.*?FMOV\s(\d{1,2})\s0.*')
        fmov_mask_bladder_down_pattern = re.compile(r'.*?FMOV\s(\d{1,2})\s1.*')

        fmov_mask_position2_pattern = re.compile(r'.*?FMOV\s(\d{1,2})\s2.*')
        fmov_mask_position3_pattern = re.compile(r'.*?FMOV\s(\d{1,2})\s3.*')
        fmov_mask_position4_pattern = re.compile(r'.*?FMOV\s(\d{1,2})\s4.*')

        fliftup_mask_pattern = re.compile(r'.*SCR.*?FLIFTUP\s(\d{1,2})\s.*')

        start_time = int(time.time())
        end_time = start_time

        self.logging.info("\ncalling simulate_strip_movements_until_log_event, log event = " + wait_for_value + " \n")

        consolidated_buffer = ""
        lb = None

        while wait_for_value not in consolidated_buffer:
            if (end_time - start_time) > wait_timeout_secs:
                msg = 'ERROR: Timeout waiting for "{}"'.format(wait_for_value)
                if test_step:
                    assert False, msg
                else:
                    self.logging.info(msg)
                    break

            end_time = int(time.time())

            if initial_command is not None:
                self.logging.info("\ncalling initial command in simulate_strip_movements_until_log_event\n")
                log_buffer = self.wait_for_serial_output("", timeout=10, test_step=test_step,
                                                         wrapped_command=initial_command)
                initial_command = None
            else:
                log_buffer = self.wait_for_serial_output("")

            if lb is not None:
                log_buffer = lb if log_buffer is None else lb + "\n" + log_buffer

            if log_buffer is not None:

                _handle_re_pattern_match(fmov_mask_home_pattern, log_buffer, lb,
                                         self._handle_move_home_pattern, None)

                log_buffer, lb = _handle_re_pattern_match(fmov_mask_bladder_down_pattern, log_buffer, lb,
                                                          self._handle_bladder_down_pattern, log_buffer)

                for cmd_id, reStr in enumerate(
                        [fmov_mask_position2_pattern, fmov_mask_position3_pattern, fmov_mask_position4_pattern]):
                    _handle_re_pattern_match(reStr, log_buffer, lb,
                                             self._handle_move_position_pattern, cmd_id)

                log_buffer, lb = _handle_re_pattern_match(fliftup_mask_pattern, log_buffer, lb,
                                                          self._handle_fliftup_pattern, log_buffer)

                log_buffer, lb = _handle_re_pattern_match(pv_mask_pattern, log_buffer, lb,
                                                          self._handle_pv_pattern, log_buffer)

                consolidated_buffer += log_buffer

        # Loop terminates when wait_for_value is found or timeout
        if wait_for_value in consolidated_buffer:
            msg = 'Wait_for found expected item: "{}"'.format(wait_for_value)
            self.logging.info(msg)

    def _turn_on_led_for_edge_detect(self, value=LED_AS_WHITE_VALUE):
        self.strip.write_pot(LED_LOOKUP["LED_0"], value)

    def _turn_off_led_after_edge_detect(self):
        self.strip.write_pot(LED_LOOKUP["LED_0"], LED_AS_OFF_VALUE)

    @classmethod
    def do_login_admin(cls):
        cls.do_login(ADMIN_PWD)

    @classmethod
    def do_login_user(cls):
        cls.do_login(GENERAL_USER_PWD)

    # region patient_test_workflow
    @nottest
    def _select_patient_test_from_home_screen(self):
        return self.touch_ui_object(self.po.home_screen.patient_test_button, wait_for=PATIENT_DETAIL_SCREEN)

    def _select_and_cancel_patient_test(self):
        self._select_patient_test_from_home_screen()
        self._leave_patient_details_form()
        self._confirm_patient_no_details()
        self._cancel_running_test(HOME_SCREEN_INDICATOR)

    @nottest
    def _select_test_sample_type(self, use_plasma):
        self.wait_for_serial_output(UI_STRINGS.SELECT_SAMPLE_TYPE_SCREEN, test_step=True)
        if use_plasma:
            self.touch_ui_object(self.po.popups.select_plasma)
        else:
            self.touch_ui_object(self.po.popups.select_fingerstick)

        # confirm selection
        self.sleep(ANIM_MIN_WAIT)
        self.touch_ui_object(self.po.popups.confirm_button)

    def _select_sample_type(self, assay, sample_type):
        logs = list()
        sample_blood3_map = {
            "plasma": self.po.popups.select_plasma_ddimer,
            "capillary": self.po.popups.select_capillary_ddimer,
            "venous": self.po.popups.select_venous_ddimer,
        }
        sample_blood2_map = {
            "capillary": self.po.popups.select_capillary_HbA1c,
            "venous": self.po.popups.select_venous_HbA1c,
        }
        sample_nasal_np_map = {
            "nasal": self.po.popups.select_nasal_covid_anti,
            "nasal_swab": self.po.popups.select_nasal_covid_anti,
            "nasopharyngeal": self.po.popups.select_np_covid_anti,
        }
        sample_generic_2_map = {  # generic sample type selection with 2 options
            "top": self.po.popups.select_nasal_covid_anti,
            "bottom": self.po.popups.select_np_covid_anti
        }
        sample_generic_1_map = {  # generic sample type selection with 1 option
            "nasal": self.po.popups.select_nasal_covid_anti_rsv,
            "nasal_swab": self.po.popups.select_nasal_covid_anti_rsv,
            "only": self.po.popups.select_nasal_covid_anti_rsv
        }
        sample_type_map = {
            "crp": sample_blood3_map,
            "ddimer": sample_blood3_map,
            "ntprobnp": sample_blood3_map,
            "inr": sample_blood2_map,
            "hba1c": sample_blood2_map,
            "covidanti": sample_nasal_np_map,
            "covid": sample_nasal_np_map,
            "fluvidcustom": sample_nasal_np_map,
            "fluvid_clinical": sample_generic_1_map,
            "generic1": sample_generic_1_map,
            "generic2": sample_generic_2_map,
        }

        assay = assay.replace('-', '').lower()
        sample_type = sample_type.lower()
        if sample_type == "fingerstick_blood":
            sample_type = "capillary"  # same sample type, renamed
        if sample_type is not None:
            logs.append(self.wait_for_serial_output(GUI_MODAL, test_step=True))
            if assay in sample_type_map:
                if sample_type in sample_type_map[assay]:
                    logs.append(self.touch_ui_object(sample_type_map[assay][sample_type]))
                else:
                    message = "Incorrect sample type passed: for {} '{}'".format(assay, sample_type)
                    self.logging.error(message)
                    raise ValueError(message)
            else:
                message = "Incorrect assay passed: for {} '{}'".format(assay, sample_type)
                self.logging.error(message)
                raise ValueError(message)

        self.sleep(ANIM_MIN_WAIT)
        logs.append(self.touch_ui_object(self.po.popups.confirm_button))
        return self._concatenate_logs(logs)

    def _leave_patient_details_form(self):
        touch_log = self.touch_ui_object(self.po.shared_objects.next_button)
        return touch_log if isinstance(touch_log, str) else ""

    def _confirm_patient_no_details(self, wait=True):
        logs = list()
        logs.append(self.wait_for_serial_output(UI_STRINGS.NO_PATIENT_DETAILS, timeout=3))
        self.sleep(0.5)
        logs.append(self.touch_ui_object(self.po.popups.patient_confirm_button))
        if wait:
            logs.append(self._wait_for_insert_strip_screen())
        return self._concatenate_logs(logs)

    def _confirm_patient_details(self):
        # Confirm patient details
        logs = list()
        logs.append(self.wait_for_serial_output(GUI_MODAL, timeout=3))
        self.sleep(0.5)
        logs.append(self.touch_ui_object(self.po.popups.confirm_button))
        logs.append(self._wait_for_insert_strip_screen())
        return self._concatenate_logs(logs)

    def _enter_patient_id_and_name(self, patient_id=None, first_name=None, last_name=None):
        """Login helper method can be used after power on

            :param string patient_id: Patient ID to key in
            :param string first_name: First Name to key in
            :param string last_name : Last Name to key in

        """
        self.touch_ui_object(
            self.po.patient_detail_entry.patient_id_field_pd_stand)
        self.sleep(ANIM_MIN_WAIT)

        if patient_id is not None:
            self.text_entry(type_input=patient_id, start_upper=True)

        self.touch_ui_object(self.po.keyboard.enter_button)
        self.sleep(ANIM_MIN_WAIT)

        if last_name is not None:
            self.text_entry(type_input=last_name, start_upper=True)

        self.touch_ui_object(self.po.keyboard.enter_button)
        self.sleep(ANIM_MIN_WAIT)

        if first_name is not None:
            self.text_entry(type_input=first_name, start_upper=True)

    def _add_patient_details(self, patient_id=None, first_name=None, last_name=None):
        self.patient_id = patient_id
        self.first_name = first_name
        self.last_name = last_name
        logs = list()

        if (patient_id is not None) or (first_name is not None) or (last_name is not None):
            self._enter_patient_id_and_name(patient_id, first_name, last_name)

            logs.append(self._leave_patient_details_form())
            logs.append(self._confirm_patient_details())
        else:
            logs.append(self._leave_patient_details_form())
            logs.append(self._confirm_patient_no_details())
        return self._concatenate_logs(logs)

    # endregion

    # region pooled_test_workflow
    @nottest
    def _enable_pooled_test_in_settings(self):
        # select settings from home screen
        self.touch_ui_object(self.po.home_screen.settings_button, wait_for=SETTINGS_SCREEN)
        if BaseTestCase.uut_meta.version.combined >= packaging.version.Version("1.28.0.RC0"):
            self.touch_ui_object(self.po.settings_po.test_management)
            self.wait_for_serial_output(TEST_MANAGEMENT_GUI)
            self.touch_ui_object(self.po.settings_po.enable_pooled_test_button_tm)
            self.touch_ui_object(self.po.settings_po.back_button)
        else:
            # activate pooled tests in settings
            self.touch_ui_object(self.po.settings_po.enable_pooled_test_button)
            # go back to home screen

        self.touch_ui_object(self.po.settings_po.home_button, wait_for=HOME_SCREEN_INDICATOR)

    @nottest
    def _select_pooled_test_from_home_screen(self):
        # select pooled test on home screen
        self.touch_ui_object(self.po.home_screen.pooled_test_button, wait_for=PATIENT_DETAIL_SCREEN)

    def _add_a_patient_pooled_patient_list_screen(self):
        self.touch_ui_object(self.po.pooled_patient_list.add_a_patient_button)

    def _confirm_pooled_patient_no_details(self):
        self.wait_for_serial_output(UI_STRINGS.NO_PATIENT_DETAILS, timeout=3)
        self.sleep(0.5)
        self.touch_ui_object(self.po.popups.patient_confirm_button)

    def _confirm_pooled_patient_details(self):
        self.wait_for_serial_output(UI_STRINGS.CONFIRM_PATIENT_DETAILS, timeout=3)
        self.sleep(0.5)
        self.touch_ui_object(self.po.popups.confirm_button)

    def _add_single_patient_details_pooled_test(self, patient_id, first_name, last_name):
        self.patient_id = patient_id
        self.first_name = first_name
        self.last_name = last_name

        if (patient_id is not None) or (first_name is not None) or (last_name is not None):
            self._enter_patient_id_and_name(patient_id, first_name, last_name)

            self._leave_patient_details_form()
            self._confirm_pooled_patient_details()
        else:
            self._leave_patient_details_form()
            self._confirm_pooled_patient_no_details()

    def _add_pooled_patients_details(self, patient_table):

        for idx, patient in enumerate(patient_table, start=1):
            # NOTE: "**dict" unpacks the dictionary as a set of named arguments
            self._add_single_patient_details_pooled_test(**patient)
            self.logging.info("Added Patient {} : {patient_id} , {first_name} , {last_name}".format(idx, **patient))

            self.sleep(MINIMAL_PAUSE)

            if idx < len(patient_table):  # click on Add a patient on pooled patient list
                self._add_a_patient_pooled_patient_list_screen()
                self.sleep(MINIMAL_PAUSE)
            else:  # leave pooled list screen
                self._leave_patient_details_form()

    # endregion

    # region qc_test_workflow
    @nottest
    def _select_qc_test_from_home_screen(self):
        self.touch_ui_object(self.po.home_screen.quality_control_button, wait_for=QC_MENU_SCREEN)

        return self.touch_ui_object(self.po.quality_control.qc_test, wait_for=INSERT_STRIP_SCREEN)

    def _select_qc_level_and_qc_lot_number(self, qc_level=qc_level_2, lot_number=QC_LOW_LOT_NUMBER):
        """
        Choose the QC level from the screen, qc levels are page objects from
        framework/page_objects/quality_control/qc_menu_standalone.py
        @param qc_level: page object for QC level button
        @param lot_number: str | int : QC lot number to enter, hyphens will be automatically removed
        @return: str: serial log
        """
        logs = list()
        logs.append(self.wait_for_serial_output(GUI_MODAL, test_step=True))

        # confirm QC test selection
        logs.append(self.touch_ui_object(self.po.popups.confirm_button))

        self.sleep(MINIMAL_PAUSE)

        logs.append(self.touch_ui_object(qc_level))

        logs.append(self.wait_for_serial_output(QC_LOT_NUMBER_SCREEN, test_step=True))

        # Convert integers and hyphenated qc numbers to just the numbers
        lot_number = "{}".format(lot_number).replace("-", "")
        self.text_entry(lot_number)

        logs.append(self.touch_ui_object(self.po.shared_objects.next_button))

        return self._concatenate_logs(logs)

    # endregion

    # region shared_test_workflow
    def _wait_for_insert_strip_screen(self):
        return self.wait_for_serial_output(INSERT_STRIP_SCREEN, test_step=True)

    def _open_door_and_insert_strip(self, scan_lot_file=True, during_test_workflow=True):
        """
        Handles strip insert and lot file read sequence. This first waits for a UI Event,
        `INSERT_STRIP_SCREEN`, then opens the door, and inserts the strip. Also based on the `scan_lot_file`
        argument, this will also read lot file and stores it in SD card.

        Args:
            scan_lot_file (bool): Indicate whether the lot file to be read in this sequence
                                    (default: True)
            during_test_workflow (bool): Is the strip being inserted during a test workflow (default: True)
        """
        logs = list()
        if during_test_workflow:
            logs.append(self._wait_for_insert_strip_screen())

        logs.append(self._open_the_door())

        # Insert Strip
        if scan_lot_file:
            logs.append(self._insert_a_strip_and_read_lot_file())
        else:
            logs.append(self._insert_a_strip("XMSG_STRIP_DETECTED"))
            if during_test_workflow:
                logs.append(self.wait_for_serial_output(TEST_RUN_READY))
        return self._concatenate_logs(logs)

    def _insert_a_strip_and_read_lot_file(self):
        logs = list()
        logs.append(self._insert_a_strip(GUI_MODAL))

        logs.append(self._read_calibration_lot_file())

        return self._concatenate_logs(logs)

    def _read_calibration_lot_file(self, retry=True):
        _serOut = ""
        ser_out = ""
        self.sleep(MINIMAL_PAUSE)
        if retry:
            self.touch_ui_object(self.po.popups.manual_install_button)

            _serOut = self.wait_for_serial_output("SCH_STATE_LOT_FETCH_NFC_SCAN",
                                                  test_step=True)
        else:
            self.touch_ui_object(self.po.errors.ok_button_error003)

        # The TEST_RUN_READY indication often arrives in the same serial data as the
        # SCH_STATE_LOT_FETCH_NFC_SCAN, ensure it's not there already before pending

        if TEST_RUN_READY not in _serOut:
            ser_out = self.wait_for_serial_output(TEST_RUN_READY,
                                                  test_step=(not retry),
                                                  error_condition="Invalid Lot Cal File")

            if not ser_out:
                if retry:
                    # Failure reading the lot file
                    # Acknowledge the dialog, and retry
                    self.sleep(2)
                    self._read_calibration_lot_file(False)
        return self._concatenate_logs([_serOut, ser_out])

    def _confirm_test_type(self):

        self.wait_for_serial_output(UI_STRINGS.CONFIRM_TST_TYPE)

        self.touch_ui_object(self.po.popups.popup_confirm_test_type.confirm_button_ctt)

    def _wait_for_add_sample_indication(self, timeout=30, clear_timestamps=True):

        return self.wait_for_serial_output(
            ADD_SAMPLE_INDICATOR,
            timeout=timeout,
            test_step=True,
            clear_timestamps=clear_timestamps
        )

    def _add_sample(self):
        log = self.wait_for_serial_output(
            CLOSE_DOOR_INDICATOR,
            test_step=True,
            wrapped_command=self.strip.add_sample
        )

        self.strip.set_sample_detect_2()
        return log

    @nottest
    def _cancel_running_test(self, expected_state):
        self.touch_ui_object(self.po.test_process.cancel_button_insert_strip, wait_for=UI_STRINGS.CANCEL_TEST_PROGRESS)

        # POC-3744 - delay to try and avoid fifo Error
        self.sleep(MINIMAL_PAUSE)
        ser_out = self.touch_ui_object(self.po.test_process.cancel_test_progress_yes)
        if expected_state not in ser_out:
            self.wait_for_serial_output(expected_state)

    def _wait_for_test_result_screen(self):
        return self.wait_for_serial_output(TEST_RESULT_SCREEN,
                                           timeout=20,
                                           test_step=True)

    @nottest
    def _select_finish_from_test_results_screen(self):
        self.touch_ui_object(self.po.shared_objects.finish_button)

    @nottest
    def _select_finish_and_wait_for_test_result_upload(self):
        self._select_finish_from_test_results_screen()
        self.wait_for_serial_output(FINISH_TEST_SAVE_AND_UPLOAD, test_step=True)

    def _postprocess_results(self, results_valid=True, comment=None, accept=True):
        if accept:
            if isinstance(comment, str):
                self.touch_ui_object(self.po.test_result.comment_button)
                self.sleep(KEY_PRESS_WAIT)
                self.touch_ui_object(self.po.test_comment.comment_detail)
                self.sleep(KEY_PRESS_WAIT)
                self.touch_ui_object(self.po.test_comment.comment_field)
                self.sleep(KEY_PRESS_WAIT)
                self.text_entry(comment, start_upper=True)
                self.touch_ui_object(self.po.keyboard.enter_button)
                self.sleep(ANIM_MIN_WAIT)
        else:
            if comment is None:
                comment = "There needs to be a comment for a reject result"

            self.touch_ui_object(self.po.test_result.comment_button)
            self.sleep(KEY_PRESS_WAIT)

            if results_valid:
                self.touch_ui_object(self.po.test_comment.reject_result_button)
                self.sleep(ANIM_MIN_WAIT)
                self.touch_ui_object(self.po.popups.confirm_button)
                self.sleep(KEY_PRESS_WAIT)

            self.text_entry(comment)
            self.sleep(KEY_PRESS_WAIT)

            self.touch_ui_object(self.po.keyboard.enter_button)
            self.sleep(ANIM_MIN_WAIT)

    def clear_error_and_complete_to_end(self, wait_for_test_screen=True, finish_from_test_result=True,
                                        open_the_door=True, remove_strip=True, postprocess_results=False,
                                        results_valid=True, comment=None, accept=True, qc_policy_enabled=False,
                                        close_door=True, specific_error_button=None):
        self.sleep(MINIMAL_PAUSE)
        # This is unspecific, but will cover many errors for now
        if specific_error_button:
            self.touch_ui_object(specific_error_button)
        else:
            self._clear_3line_error()
        self.complete_to_end(wait_for_test_screen, finish_from_test_result,
                             open_the_door, remove_strip, postprocess_results,
                             results_valid, comment, accept, qc_policy_enabled, close_door)

    def complete_to_end(self, wait_for_test_screen=True, finish_from_test_result=True,
                        open_the_door=True, remove_strip=True, postprocess_results=False,
                        results_valid=True, comment=None, accept=True, qc_policy_enabled=False, close_door=True):
        time_end_of_test = None
        if wait_for_test_screen:
            self._wait_for_test_result_screen()
            time_end_of_test = time.time()
            self.sleep(2)

        if postprocess_results:
            self._postprocess_results(accept=accept, results_valid=results_valid, comment=comment)

        if finish_from_test_result:
            self._select_finish_from_test_results_screen()
            self.wait_for_serial_output(SCH_STATE_IDLE, test_step=False)

        if open_the_door:
            self._open_the_door()

        if remove_strip:
            self._remove_a_strip()

        if close_door:
            self._close_the_door()

        if qc_policy_enabled:
            self.sleep(ANIM_MED_WAIT)
            self.touch_ui_object(self.po.shared_objects.home_button)

        self._wait_for_home_screen()

        LotFileFromDevice().read_lot_file_with_script(LOT_FILE)

        output = self._get_spectrometer_register_data()
        assert self.verify_spectro_led_is_off(output), "ERROR SPECTRO LED NOT OFF"
        assert self.verify_clock_divisor_is_not_zero(output), "ERROR CLOCK DIVISOR IS ZERO"

        return time_end_of_test

    def remove_strip_and_close_door(self):
        self._remove_a_strip()
        self._close_the_door()

    # endregion

    # region install_lcf_settings
    def navigate_to_tst_management(self, user=USERNAME_ADMIN, settings_applied=False):
        self.touch_ui_object(self.po.home_screen.settings_button)
        self.wait_for_serial_output(SETTINGS_SCREEN)

        if user == USERNAME_ADMIN:
            if settings_applied:
                self.touch_ui_object(self.po.settings_po.test_management_with_builtin_users_but_settings_applied)
            else:
                self.touch_ui_object(self.po.settings_po.test_management)
        else:
            self.touch_ui_object(self.po.settings_po.test_management_gu_detail)
        self.wait_for_serial_output(TEST_MANAGEMENT_GUI)

    def settings_install_lcf(self, assay_first_load=False, do_login=True, user=USERNAME_ADMIN, settings_applied=False):
        """
        Install LCF via the settings menu.
         NB settings_applied as True only currently works as admin user
        @param assay_first_load: bool: default False, set to True if we expect a units change alert
        @param do_login: bool: default True, set False if we are already logged in
        @param user: str: which user we are already logged in as, to determine what settings menu to expect
        @param settings_applied: bool: default False, pass in True if any connect settings have been applied
        @return: None
        """
        if do_login:
            self.do_login_admin()
            user = USERNAME_ADMIN

        self.navigate_to_tst_management(user=user, settings_applied=settings_applied)

        self.touch_ui_object(self.po.settings_po.install_lcf)
        self.wait_for_serial_output("SCRN_INST_LOTC")

        self.wait_for_serial_output("Saved LOT file", test_step=True, timeout=20)

        if assay_first_load:
            self.wait_for_serial_output(UI_STRINGS.UNITS_CHANGE_GUI, test_step=True)
            self.sleep(MINIMAL_PAUSE)
            self.touch_ui_object(self.po.settings_po.uom_ok_button)
            self.sleep(MINIMAL_PAUSE)
        else:
            self.sleep(4)

            # clear out serial buffer
        BaseTestCase.last_serial_data = None

        self.touch_ui_object(self.po.settings_po.back_button)
        self.wait_for_serial_output(TEST_MANAGEMENT_GUI)
        self.touch_ui_object(self.po.settings_po.back_button)
        self.wait_for_serial_output(SETTINGS_SCREEN)
        self.touch_ui_object(self.po.settings_po.home_button)
        self.wait_for_serial_output("SCRN_HOME")
        if do_login:
            self.touch_ui_object(self.po.home_screen.logout_button)
            self.wait_for_serial_output("SCRN_LOGIN")

    def settings_install_lcf_with_error(self, expected_error="ERROR: Lot file already installed",
                                        is_test_step=False, navigate=True, do_login=True,
                                        settings_applied=False):
        """
        Install LCF via setting screen, but expect it to fail
        @param expected_error: str: expected error string (the last string we expect to see in the log)
        @param is_test_step: bool: default False: passed through to wait_for_serial_output
        @param navigate: bool: default True: do we need to navigate to Settings > Test Mgmt > LCF install?
        @param do_login: bool: default True: do we need to log in?
        @param settings_applied: default False: are there Connect settings applied, e.g. Region?
        @return: str log
        """

        if do_login:
            self.do_login_admin()

        if navigate:
            self.touch_ui_object(self.po.home_screen.settings_button)
            self.wait_for_serial_output(SETTINGS_SCREEN)

            if settings_applied:
                self.touch_ui_object(self.po.settings_po.test_management_with_builtin_users_but_settings_applied)
            else:
                self.touch_ui_object(self.po.settings_po.test_management)
            self.wait_for_serial_output(TEST_MANAGEMENT_GUI)

            self.touch_ui_object(self.po.settings_po.install_lcf)
            self.wait_for_serial_output("SCRN_INST_LOTC")

        return self.wait_for_serial_output(expected_error,
                                           test_step=is_test_step,
                                           timeout=30)

    def demand_load_lcf_with_warning(self):

        self.do_login_admin()

        self.touch_ui_object(self.po.home_screen.settings_button)
        self.wait_for_serial_output(SETTINGS_SCREEN)

        self.touch_ui_object(self.po.settings_po.test_management)
        self.wait_for_serial_output(TEST_MANAGEMENT_GUI)

        self.touch_ui_object(self.po.settings_po.install_lcf)
        self.wait_for_serial_output("SCRN_INST_LOTC")

        self.wait_for_serial_output("Saved LOT file", test_step=True, timeout=20)
        self.wait_for_serial_output(UI_STRINGS.UNITS_CHANGE_GUI, test_step=True)

        self.sleep(MINIMAL_PAUSE)
        self.touch_ui_object(self.po.settings_po.uom_ok_button)
        self.sleep(MINIMAL_PAUSE)

        # clear out serial buffer
        BaseTestCase.last_serial_data = None

        self.touch_ui_object(self.po.settings_po.back_button)
        self.wait_for_serial_output(TEST_MANAGEMENT_GUI)
        self.touch_ui_object(self.po.settings_po.back_button)
        self.wait_for_serial_output(SETTINGS_SCREEN)
        self.touch_ui_object(self.po.settings_po.home_button)
        self.wait_for_serial_output("SCRN_HOME")
        self.touch_ui_object(self.po.home_screen.logout_button)
        self.wait_for_serial_output("SCRN_LOGIN")

    # endregion

    # region run_test
    @nottest
    def run_dry_qc_test(self, qc_lot_number, strip_lot=None, error_condition=TEST_RUN_ERRORS,
                        lot_file=None, script_timeout=90, clear_timestamps=False, qc_level=qc_level_2):
        """
        Run a qc test using a dry lot cal file. Must be called from Home screen, and it will finish on the Home
        screen.

        @param qc_lot_number: str: QC lot number to enter, without hyphens e.g. 1000000000000161
        @param strip_lot: str tuple: Lot and strip number to be set with barcode override e.g.("5001034", "10001").
        @param error_condition: list | str: Error(s) to check for during test processing.
        @param lot_file: str: path to binary or .lct lot file.  If provided it will scan this lot file.
        @param script_timeout: int: time out after this number of seconds if test does not complete.
        @param clear_timestamps: bool: Default False, True to remove timestamps from test log.
        @param qc_level: page object for which qc level to select
        @return: serial output of whole test run.
        """
        if strip_lot:
            self.override_strip_barcode(*strip_lot)

        if lot_file:
            if ".lct" in lot_file.lower():
                assert self.overwrite_and_program_new_lot_file(lct_file_path=lot_file)
            else:
                assert self.overwrite_and_program_new_lot_file(file1=lot_file,
                                                               file0="uom_error_case_binaries/file0.bin"), \
                    'Error programming new tag.'

        log = self._select_qc_test_from_home_screen()
        log += self._open_door_and_insert_strip(scan_lot_file=bool(lot_file))
        log += self._select_qc_level_and_qc_lot_number(qc_level=qc_level, lot_number=qc_lot_number)
        log += self._wait_for_add_sample_indication(timeout=script_timeout, clear_timestamps=clear_timestamps)
        log += self._add_sample()
        log += self._close_the_door()

        script_output = self.wait_for_serial_output(SCRIPT_COMPLETE,
                                                    timeout=script_timeout,
                                                    error_condition=error_condition,
                                                    test_step=False,
                                                    clear_timestamps=clear_timestamps
                                                    )
        if not script_output:
            self.logging.info("Error condition found during dry QC test run")
            self.wait_for_serial_output(GUI_MODAL)
            self.clear_error_and_complete_to_end()
            return log
        else:
            log += script_output

        self.complete_to_end()

        return log

    @nottest
    def run_dry_patient_test(self, test_type, sample_type, strip_lot=None, error_condition=TEST_RUN_ERRORS,
                             lot_file=None, patient_id=None, first_name=None, last_name=None, script_timeout=90,
                             comment=None,
                             clear_timestamps=True,
                             stop_at_result=False):
        """
        Run a patient test using a dry lot cal file. Must be called from Home screen, and it will finish on the Home
        screen, unless stop_at_result is set, in which case it will stop at the result screen.

        @param test_type: str: The type of test to be run, used to select (tap) the correct sample type.
        @param sample_type: str: Sample type to be selected.
        @param strip_lot: str tuple|str: Lot and strip number to be set with barcode override e.g.("5001034", "10001").
                          if just str passed in, use as lot and assume default strip number
        @param error_condition: list | str: Error(s) to check for during test processing.
        @param lot_file: str: path to binary or .lct lot file.  If provided it will scan this lot file.
        @param patient_id: Patient ID to enter on Patient Detail Entry screen.
        @param first_name: Patient's first name to enter on Patient Detail Entry screen.
        @param last_name: Patient's last name to enter on Patient Detail Entry screen.
        @param script_timeout: int: time out after this number of seconds if test does not complete.
        @param comment: str: Optional string to use as comment on result
        @param clear_timestamps: bool: False to keep the timestamps from the log.
        @param stop_at_result: bool: default False, set to True to stop at result screen without finishing
        @return: serial output of whole test run.
        """
        if strip_lot:
            if isinstance(strip_lot, tuple):
                self.override_strip_barcode(*strip_lot)
            else:
                self.override_strip_barcode(strip_lot)

        if lot_file:
            if ".lct" in lot_file.lower():
                assert self.overwrite_and_program_new_lot_file(lct_file_path=lot_file)
            else:
                assert self.overwrite_and_program_new_lot_file(file1=lot_file,
                                                               file0="uom_error_case_binaries/file0.bin"), \
                    'Error programming new tag.'

        log = self._select_patient_test_from_home_screen()
        log += self._add_patient_details(patient_id, first_name, last_name)
        log += self._open_door_and_insert_strip(scan_lot_file=bool(lot_file))
        log += self._select_sample_type(assay=test_type, sample_type=sample_type)
        log += self._wait_for_add_sample_indication(timeout=script_timeout, clear_timestamps=clear_timestamps)
        log += self._add_sample()
        log += self._close_the_door()

        script_output = self.wait_for_serial_output(SCRIPT_COMPLETE,
                                                    timeout=script_timeout,
                                                    error_condition=error_condition,
                                                    test_step=False,
                                                    clear_timestamps=clear_timestamps
                                                    )
        if not script_output:
            self.logging.info("*** Error condition found during dry patient test run")
            log += self.wait_for_serial_output(GUI_MODAL)
            if stop_at_result:
                buttons = self.autodetect_modal_buttons()
                # Dismiss any error dialog to get to result screen
                buttons['right'].touch()
                self._wait_for_test_result_screen()
            else:
                self.clear_error_and_complete_to_end(comment=comment, postprocess_results=comment)
            return log
        else:
            log += script_output
            if stop_at_result:
                self._wait_for_test_result_screen()
            else:
                self.complete_to_end(comment=comment, postprocess_results=comment)

        return log

    def execute_dry_lcf(self, error_condition=SCRIPT_RUNNER_ERROR, lot_file=None,
                        log_in=True, patient_id=None, first_name=None, last_name=None, scan_lot_file=True,
                        sample_type="Plasma", assay=None, script_timeout=90, test_processing_log=False,
                        qc_lot_number=None, progress_check=None, qc_level=qc_level_2, expect_expired=False,
                        qc_policy_enabled=False, script_end_indicator=SCRIPT_COMPLETE,
                        ):
        """
        Run a patient or QC test with a dry LCF. Instrument must display the home screen when this method is called. It
        will return the serial output as a byte array.

        @param error_condition: list | str: Error condition to check for in wait_for_serial_output method.
        @param lot_file: str: path to binary or .lct lot file.
        @param qc_lot_number: optional str: QC lot number to enter, if provided.  If None, indicates patient test.
        @param qc_level: optional page object: the level to select (default "low level" = level 2)
        @param expect_expired: bool: default False, if True we expect QC expiry
        @param qc_policy_enabled: bool: default False, set True if policy is enabled
        @param log_in: bool: true to log in before running the lcf, False if already logged in.
        @param patient_id: str: patient ID to enter on the instrument, if qc_lot_number = None
        @param first_name: str: patient's first name to enter on the instrument, if qc_lot_number = None
        @param last_name: str: patient's last name to enter on the instrument, if qc_lot_number = None
        @param scan_lot_file: bool: True to install the lot file before running it
        @param sample_type: str: sample type to choose, if qc_lot_number = None
        @param assay: str: assay being run (used to select the correct sample type button).
        @param script_timeout: int: timeout in seconds from closing the door to test result display.
        @param test_processing_log: bool: If True, returns the test processing log rather than the log from after we
            select 'Finish'
        @param progress_check: optional method: check to perform while test is processing.
        @param script_end_indicator: optional alternate string to wait for end of test
        @return: str: serial output from the point of pressing 'Finish'
        """
        progress_result = ""

        if scan_lot_file:
            if ".lct" in lot_file.lower():
                assert self.overwrite_and_program_new_lot_file(lct_file_path=lot_file)
            else:
                assert self.overwrite_and_program_new_lot_file(file1=lot_file,
                                                               file0="uom_error_case_binaries/file0.bin"), \
                    'Error programming new tag.'

        if log_in:
            self.do_login_user()

        if qc_lot_number:
            qc_lot_number = qc_lot_number.replace("-", "")
            # QC test
            self._select_qc_test_from_home_screen()
            self._open_door_and_insert_strip(scan_lot_file=scan_lot_file)
            self._select_qc_level_and_qc_lot_number(qc_level=qc_level, lot_number=qc_lot_number)
        else:
            # Patient test
            self._select_patient_test_from_home_screen()
            self._add_patient_details(patient_id, first_name, last_name)
            self._open_door_and_insert_strip(scan_lot_file=scan_lot_file)
            self._select_sample_type(assay=assay, sample_type=sample_type)
            if expect_expired:
                return self.wait_for_serial_output(UI_STRINGS.QC_EXPIRED)

        # Rest is common for QC/PT
        self._wait_for_add_sample_indication()

        self._add_sample()

        self._close_the_door()

        if progress_check:
            # run a check after the door has closed
            progress_result = progress_check()

        script_output = self.wait_for_serial_output(script_end_indicator,
                                                    timeout=script_timeout,
                                                    error_condition=error_condition,
                                                    test_step=False,
                                                    clear_timestamps=False
                                                    )
        if not script_output:
            self.logging.info("Error condition found during dry run")
            return script_output

        test_complete = self.wait_for_serial_output(TEST_SAVE_AND_UPLOAD,
                                                    timeout=60,
                                                    test_step=False,
                                                    error_condition=error_condition)

        self.complete_to_end(qc_policy_enabled=qc_policy_enabled)

        if progress_check:
            return progress_result
        elif test_processing_log:
            return script_output
        else:
            return test_complete

    # endregion

    def _clear_barcode_read_error(self):
        _o = self.wait_for_serial_output(
            "Test Strip Reading Error",
            timeout=5)
        self.sleep(MINIMAL_PAUSE)
        self.touch_ui_object(self.po.errors.ok_button_error003)
        self.sleep(ANIM_MIN_WAIT)

    def _retry_with_another_strip(self, wait_for):
        # Clear down back to the Idle Screen
        self._clear_barcode_read_error()
        self._remove_a_strip()
        self._close_the_door()

        self._wait_for_home_screen()
        self._select_patient_test_from_home_screen()
        self._add_patient_details(self.patient_id, self.first_name, self.last_name)
        self._open_the_door()
        self._insert_a_strip(wait_for, False)

    def _insert_a_strip(self, wait_for, retry=True):
        ser_out = self.wait_for_serial_output(
            wait_for,
            timeout=30,
            error_condition=XMSG_BARCODE_MISREAD,
            wrapped_command=self.strip.insert_strip)

        if not ser_out:
            if retry:
                # BARCODE Read Error - retry
                self._retry_with_another_strip(wait_for)
            else:
                assert False, "Failure on strip insert"
        return ser_out

    def _remove_a_strip(self):
        return self.wait_for_serial_output(
            STRIP_REMOVED_ACK,
            timeout=5,
            test_step=True,
            wrapped_command=self.strip.remove_strip
        )

    def _open_the_door(self, wait_for=FMIX_COMMAND_COMPLETE, test_step=True, wait_for_a_response=True):
        ser_output = None
        try:
            DebugPiGPIO().set_debugIO_CI_event(True)  # push event pin high when open_door is called
            self._set_default_fsp_mappings()

            if wait_for_a_response:
                ser_output = self.wait_for_serial_output(wait_for,
                                                         timeout=15,
                                                         test_step=test_step,
                                                         wrapped_command=self.instrument.open_door)
            else:
                self.instrument.open_door()
            return ser_output
        finally:
            # make sure that gpio is always pushed low at the end, even if an exception is raised 
            # (exception will still bubble up)
            DebugPiGPIO().set_debugIO_CI_event(False)  # push event pin low when returning

    def _close_the_door(self, wait_for=DOOR_CLOSED_ACK, test_step=True, wait_for_a_response=True):
        ser_output = None
        try:
            DebugPiGPIO().set_debugIO_CI_event(True)  # push event pin high when close_door is called
            if wait_for_a_response:
                ser_output = self.wait_for_serial_output(wait_for,
                                                         test_step=test_step,
                                                         wrapped_command=self.instrument.close_door)
            else:
                self.instrument.close_door()
            return ser_output
        finally:
            # make sure that gpio is always pushed low at the end, even if an exception is raised 
            # (exception will still bubble up)
            DebugPiGPIO().set_debugIO_CI_event(False)  # push event pin low when returning

    def _wait_for_heating_complete(self):
        self.wait_for_serial_output(
            HEATER_MONITOR_COMMAND_COMPLETE,
            timeout=135,
            test_step=True
        )

    def _wait_for_ambient_temperature_error(self):
        self.wait_for_serial_output(
            UI_STRINGS.HEATER_MONITOR_ERROR,
            timeout=35,
            test_step=True
        )

    def _wait_for_head_homed_ack(self):
        self.wait_for_serial_output(
            HEAD_HOMED_ACK,
            timeout=90,
            test_step=True
        )

    def _wait_for_edge_detect(self):
        self.wait_for_serial_output(
            SCDLS_STATUS_OK,
            timeout=30,
            test_step=True,
            error_condition=EDGE_DETECT_ERROR_CONTITIONS
        )

    def _wait_for_spectro_scan_indication(self):
        # Wait for start of dark measurements
        self.wait_for_serial_output(
            SPTM_STATUS_OK,
            timeout=25,
            test_step=True,
        )

    def _wait_for_home_screen(self):
        return self.wait_for_serial_output(HOME_SCREEN_INDICATOR, test_step=True)

    def _get_spectrometer_register_data(self):
        command = 'INS SPREG'
        wait_for = ':{TYPE:SPREG, STATUS:OK_STATUS, PAYLOAD:{}}'

        return self.wait_for_serial_output(wait_for,
                                           timeout=15,
                                           wrapped_command=command,
                                           test_step=True)

    def verify_spectro_led_is_off(self, ser_out):
        led_status = "SPREG Command Failed to produce output"
        if ser_out:
            ser_lines = ser_out.replace("\r", "").split("\n")
            for line in ser_lines:
                if 'excitationControl' in line:
                    led_status_line = line.split(": ")[1]
                    if '[' in led_status_line:
                        led_status = led_status_line.split('[')[0]
                    else:
                        led_status = led_status_line.strip()
        self.logging.info("Spectro LED status is: \"{}\"".format(led_status))

        return led_status == "0"

    def verify_clock_divisor_is_not_zero(self, ser_out):
        cl_div_status = "SPREG Command Failed to produce output"

        if ser_out:
            ser_lines = ser_out.replace("\r", "").split("\n")
            for line in ser_lines:
                if 'clockDivisor' in line:
                    cl_div_status = line.split(": ")[1].strip()

        self.logging.info("Clock Divisor value is: {}".format(cl_div_status))

        return cl_div_status != "0"

    def get_spectro_calibration_val(self):
        coefficient_lst = []

        output = self.get_spectro_calibration_values()
        output_lines = output.replace("\r", "").split("\n")

        for line in output_lines:
            if "polnomCoefficients" in line:
                coefficients = line.split(' ')
                a0 = float(coefficients[1])
                a1 = float(coefficients[2])
                a2 = float(coefficients[3])

                coefficient_lst = [a0, a1, a2]

        if len(coefficient_lst) == 0:
            coefficient_lst = self.get_spectro_calibration_val()

        return coefficient_lst

    def get_pixel_window_size(self, wavelength_min, wavelength_max):

        coefficients = self.get_spectro_calibration_val()

        a0 = coefficients[0]
        a1 = coefficients[1]
        a2 = coefficients[2]

        a0_min = a0 - float(wavelength_min)
        a0_max = a0 - float(wavelength_max)

        roots_min = np.roots([a2, a1, a0_min])  # Get roots of first equation
        roots_max = np.roots([a2, a1, a0_max])  # Get roots of second equation

        root_min = roots_min[1]  # Get positive solution
        root_max = roots_max[1]  # Get positive solution

        pixel_min = np.round(root_min)
        pixel_max = np.round(root_max)

        self.logging.info("Pixel min: {}".format(pixel_min))
        self.logging.info("Pixel max: {}".format(pixel_max))

        window_size = pixel_max - pixel_min + 1

        return int(window_size)

    def get_list_of_wavelengths(self, wavelength_min, wavelength_max):

        coefficients = self.get_spectro_calibration_val()

        a0 = coefficients[0]
        a1 = coefficients[1]
        a2 = coefficients[2]

        a0_min = a0 - float(wavelength_min)
        a0_max = a0 - float(wavelength_max)

        roots_min = np.roots([a2, a1, a0_min])  # Get roots of first equation
        roots_max = np.roots([a2, a1, a0_max])  # Get roots of second equation

        root_min = roots_min[1]  # Get positive solution
        root_max = roots_max[1]  # Get positive solution

        pixel_min = np.round(root_min)
        pixel_max = np.round(root_max)

        self.logging.info("Pixel min: {}".format(pixel_min))
        self.logging.info("Pixel max: {}".format(pixel_max))

        pixels = list(range(int(pixel_min), int(pixel_max)))
        wavelengths_lst = []

        for pixel in pixels:
            wavelength = a2 * (pixel ** 2) + a1 * pixel + a0
            wavelengths_lst.append(wavelength)

        self.logging.info(wavelengths_lst)

        return wavelengths_lst

    def get_response_time_for_fluid_error_message_038(self, wait_for):
        self.wait_for_serial_output(
            wait_for,
            timeout=240,
            test_step=True,
        )

        time_1 = time.time()

        self.wait_for_serial_output(
            FMOV_ERROR_038_FIRST_MOV,
            timeout=320,
            test_step=False,
        )

        time_2 = time.time()

        time_difference = float(time_2) - float(time_1)

        return time_difference

    def check_delete_lot_file(self, lot_file):
        output = self.file_dir(LOT_DIRECTORY)
        if lot_file in output:
            self.delete_file(r"{}\{}".format(LOT_DIRECTORY, lot_file))
        return self.file_dir(LOT_DIRECTORY)

    def copy_lot_file_command(self, lot_file_name_copy, lot_file_name_paste):
        # Copy the appropriate Lot file from those available.
        file_copy_command = "file copy \\lot\\{} {}".format(lot_file_name_copy, lot_file_name_paste)
        _ignore = self.wait_for_serial_output("RSP:{TYPE:file, STATUS:OK_STATUS",
                                              timeout=SERIAL_TIMEOUT_SEC, wrapped_command=file_copy_command)

    def catch_and_clear_hematocrit_out_of_range_error(self):
        self.wait_for_serial_output(UI_STRINGS.MODAL_ERROR_019_GUI, timeout=20)
        self.sleep(MINIMAL_PAUSE)
        self.po.errors.ok_button_error019.touch()

    def catch_and_clear_sample_concentration_out_of_range_error(self):
        self.wait_for_serial_output(UI_STRINGS.MODAL_ERROR_051_GUI, timeout=20)
        self.sleep(MINIMAL_PAUSE)
        self.po.errors.ok_button_error051.touch()

    def clear_test_operational_error(self):
        self.sleep(MINIMAL_PAUSE)
        self.po.errors.ok_button_error108.touch()

    def clear_error_no_sample(self):
        self.sleep(MINIMAL_PAUSE)
        self.po.errors.ok_button_error016.touch()

    def clear_error_lcf_106(self):
        self.sleep(MINIMAL_PAUSE)
        self.po.errors.ok_button_error106.touch()

    @nottest
    def is_last_test_invalid(self):
        """ A test result file is interpreted as invalid if testErrorCode is non-zero.

            :return: true if last test result is invalid
        """

        tr_file = TestResultList().get_last_result()

        return tr_file.tst_error_code != 0

    @staticmethod
    def get_tprogress_param_from_lot_file(lot_file):
        lf = LotFileFromDevice()
        final_script = lf.get_script_from_lot_file(lot_file)
        relevant_commands = [command for command in final_script if TPROGRESS in command]
        assert len(relevant_commands) == 1, "multiple TPROGRESS commands were identified in the lot file script"
        tprogress_cmd = relevant_commands[0].strip()
        tprogress_param = 20
        if tprogress_cmd != TPROGRESS:
            tprogress_param = int(relevant_commands[0].split(" ")[1])
        return tprogress_param

    def return_assay_run_times(self, time_before_strip_prep, time_before_add_sample, time_end_of_test,
                               time_tprogress_start=None):

        time_taken_for_strip_prep = time_before_add_sample - time_before_strip_prep
        time_taken_for_patient_test_after_sample_addition = (time_end_of_test - time_before_add_sample)
        total_time = time_end_of_test - time_before_strip_prep

        if time_tprogress_start:
            time_taken_for_patient_test_from_tprogress_start = time_end_of_test - time_tprogress_start
        else:
            time_taken_for_patient_test_from_tprogress_start = time_end_of_test

        self.logging.info(
            "time_taken_for_strip_prep : {}, time_taken_for_patient_test_after_sample_addition: {},"
            "time_taken_for_patient_test_from_tprogress_start: {}, total_time:  {}".format
            (
                time_taken_for_strip_prep,
                time_taken_for_patient_test_after_sample_addition,
                time_taken_for_patient_test_from_tprogress_start,
                total_time
            ))

        run_times = {"time_taken_for_strip_prep": time_taken_for_strip_prep,
                     "time_taken_for_patient_test_after_sample_addition":
                         time_taken_for_patient_test_after_sample_addition,
                     "time_taken_for_patient_test_from_tprogress_start":
                         time_taken_for_patient_test_from_tprogress_start,
                     "total_time": total_time}

        return run_times

    @staticmethod
    def write_assay_run_times_to_csv(data_to_write, file_name):

        csv_filename = os.path.join(os.environ["WORKSPACE"], "{0}_{1}.csv"
                                    .format(file_name, datetime.now().strftime('%d-%b-%Y_%H.%M.%S')))

        if type(data_to_write) is not list:
            data_to_write = [data_to_write]

        keys = list(data_to_write[0].keys())

        with open(csv_filename, 'w+') as f:
            write = csv.DictWriter(f, keys)
            write.writeheader()
            write.writerows(data_to_write)

    @staticmethod
    def get_units_from_tr(block_number):

        tr_file = TestResultList().get_last_result()

        displayed_units_from_tr = tr_file.result_x_quantitative_standard_unit_text(block_number=block_number)

        return displayed_units_from_tr

    @staticmethod
    def get_units_from_lot_file(result_index_number):

        result_index_number = str(result_index_number)
        lf = LotFileFromDevice()
        lf.read_lot_file(wrapped_command="file lfopen {}".format(LOT_FILE))

        expected_units_from_lot_file = lf.get_units_from_lot_file(result_index_number=result_index_number)

        return expected_units_from_lot_file

    def get_final_result_from_tr(self, block_number):
        """ Print the latest test result for this run and the final result.
            Final result is stored in result index 6 - which is 5 in TR file.
        """

        tr_file = TestResultList().get_last_result()

        final_result = tr_file.result_x_raw_value(block_number=block_number)

        final_result = round(final_result, 3)

        self.logging.info('Final result: {}'.format(final_result))

        return final_result

    def get_final_raw_signal_from_tr(self, block_number):
        """
        This method fetches the latest test result from the Test Result List and retrieves the
        final raw signal value corresponding to the specified block number.

        Args:
            block_number (int): The index of the result block (1-based) for which to retrieve the raw signal.
            This should be the result index minus one.

        Returns:
            float: The final raw signal value for the specified block.

        Logs:
            The method logs the final raw signal value for the specified block number.
        """

        tr_file = TestResultList().get_last_result()

        raw_signal_value = tr_file.result_x_raw_signal_value(block_number=block_number)

        self.logging.info('Final raw signal for result block {} : {}'.format(block_number, raw_signal_value))

        return raw_signal_value

    def get_final_qual_text_from_tr(self, block_number):
        """
        Retrieve and log the final qualitative result text for the specified test result block.

        This method fetches the latest test result from the Test Result List and retrieves the
        final qualitative result text corresponding to the specified block number.

        Args:
            block_number (int): The index of the result block (1-based) for which to retrieve
                            the qualitative text. This should be the result index minus one.

        Returns:
            str: The final qualitative result text for the specified block.

        Logs:
            The method logs the final qualitative text for the specified block number.
        """

        tr_file = TestResultList().get_last_result()

        value = tr_file.result_x_qualitative_result_text(block_number=block_number)

        self.logging.info('Final qualitative text for result block {} : {}'.format(block_number, value))

        return value

    def get_error_code_from_tr(self, block_number):
        """ Print the latest test result for this run and the final result.
        """

        tr_file = TestResultList().get_last_result()

        error_code = tr_file.result_x_error_code(block_number=block_number)

        self.logging.info(error_code)

        return error_code

    @staticmethod
    def get_quant_result_thresh_with_percent_check_block_values_from_lotfile(result_index_number):

        result_index_number = str(result_index_number)
        lf = LotFileFromDevice()
        lf.read_lot_file(wrapped_command="file lfopen {}".format(LOT_FILE))

        quant_thresh_with_percent_check_high_values = (
            lf.get_quant_result_params_thresh_with_percent_check_values_from_lot_file(result_index_number))

        return quant_thresh_with_percent_check_high_values

    @staticmethod
    def get_analytical_limits_from_lotfile(result_index_number):

        result_index_number = str(result_index_number)
        lf = LotFileFromDevice()
        lf.read_lot_file(wrapped_command="file lfopen {}".format(LOT_FILE))

        analytical_limits = lf.get_analytical_limits_from_lot_file(result_index_number)

        return analytical_limits

    def verify_thresh_with_percent_check_block_high_absolute_result(self, lot_file_thresh_block_vals,
                                                                    high_optical_signals,
                                                                    high_assay_result,
                                                                    range_assay_result,
                                                                    sense_switch=1):

        if not isinstance(high_optical_signals, list):
            high_optical_signals = [high_optical_signals]

        high_sensitivity_true = False
        verify_switch_over = False
        result = 0

        range_thresh = float(lot_file_thresh_block_vals["rangeThresh"])
        max_absolute_diff_high = float(lot_file_thresh_block_vals["maxAbsoluteDifferenceHighAssays"])
        switchover_high = float(lot_file_thresh_block_vals["percentageAbsoluteSwitchoverHighAssays"])

        high_assay_result = round(high_assay_result, 3)
        range_assay_result = round(range_assay_result, 3)

        if sense_switch == 1:
            if range_assay_result <= range_thresh:
                verify_switch_over = True
            else:
                self.logging.error('Was supposed to choose High Sensitivity Assay')

        elif sense_switch == 2:
            if high_assay_result <= range_thresh:
                verify_switch_over = True
            else:
                self.logging.error('Was supposed to choose High Sensitivity Assay')

        if verify_switch_over:
            if high_assay_result <= switchover_high:
                for val in high_optical_signals:
                    diff_in_high = abs(val - high_assay_result)
                    if round(diff_in_high, 1) <= round(max_absolute_diff_high, 1):
                        high_sensitivity_true = True
                        result = high_assay_result
                        self.logging.info('High assay Average Used as Result: {}'.format(high_assay_result))
            else:
                self.logging.error('Was supposed to choose Absolute difference')

        return high_sensitivity_true, round(result, 3)

    def verify_thresh_with_percent_check_block_high_percentage_result(self, lot_file_thresh_block_vals,
                                                                      high_optical_signals,
                                                                      high_assay_result,
                                                                      range_assay_result,
                                                                      sense_switch=1):

        if not isinstance(high_optical_signals, list):
            high_optical_signals = [high_optical_signals]

        high_sensitivity_true = False
        verify_switch_over = False
        result = 0

        range_thresh = float(lot_file_thresh_block_vals["rangeThresh"])
        max_percentage_diff_high = float(lot_file_thresh_block_vals["maxPercentageDifferenceHighAssays"])
        switchover_high = float(lot_file_thresh_block_vals["percentageAbsoluteSwitchoverHighAssays"])

        high_assay_result = round(high_assay_result, 3)
        range_assay_result = round(range_assay_result, 3)

        calculated_diff = (max_percentage_diff_high / 100) * high_assay_result

        if sense_switch == 1:
            if range_assay_result <= range_thresh:
                verify_switch_over = True
            else:
                self.logging.error('Was supposed to choose High Sensitivity Assay')

        elif sense_switch == 2:
            if high_assay_result <= range_thresh:
                verify_switch_over = True
            else:
                self.logging.error('Was supposed to choose High Sensitivity Assay')

        if verify_switch_over:
            if high_assay_result > switchover_high:
                for val in high_optical_signals:
                    diff_in_high = abs(val - high_assay_result)
                    if round(diff_in_high, 1) <= round(calculated_diff, 1):
                        high_sensitivity_true = True
                        result = high_assay_result
                        self.logging.info('High assay Average Used as Result: {}'.format(high_assay_result))
            else:
                self.logging.error('Was supposed to choose Percentage difference')

        return high_sensitivity_true, round(result, 3)

    def verify_thresh_with_percent_check_block_range_percentage_result(self,
                                                                       lot_file_thresh_block_vals,
                                                                       range_optical_signals,
                                                                       high_assay_result,
                                                                       range_assay_result,
                                                                       sense_switch=1):

        if not isinstance(range_optical_signals, list):
            range_optical_signals = [range_optical_signals]

        range_assay_true = False
        verify_switch_over = False
        result = 0

        range_thresh = float(lot_file_thresh_block_vals["rangeThresh"])
        max_percentage_diff_range = float(lot_file_thresh_block_vals["maxPercentageDifferenceRange"])
        switchover_range = round(float(lot_file_thresh_block_vals["percentageAbsoluteSwitchoverRangeAssays"]), 1)

        high_assay_result = round(high_assay_result, 3)
        range_assay_result = round(range_assay_result, 3)

        calculated_diff = (max_percentage_diff_range / 100) * range_assay_result

        if sense_switch == 1:
            if range_assay_result > range_thresh:
                verify_switch_over = True
            else:
                self.logging.error('Was supposed to choose Range Assay')

        elif sense_switch == 2:
            if high_assay_result > range_thresh:
                verify_switch_over = True
            else:
                self.logging.error('Was supposed to choose Range Assay')

        if verify_switch_over:
            if range_assay_result > switchover_range:
                for val in range_optical_signals:
                    diff_in_high = abs(val - high_assay_result)
                    if round(diff_in_high, 1) <= round(calculated_diff, 1):
                        range_assay_true = True
                        result = range_assay_result
                        self.logging.info('Range assay Average Used as Result: {}'.format(range_assay_result))
            else:
                self.logging.error('Was supposed to choose Percentage difference')

        return range_assay_true, round(result, 3)

    def verify_thresh_with_percent_check_block_range_absolute_result(self,
                                                                     lot_file_thresh_block_vals,
                                                                     range_optical_signals,
                                                                     high_assay_result,
                                                                     range_assay_result,
                                                                     sense_switch=1):

        if not isinstance(range_optical_signals, list):
            range_optical_signals = [range_optical_signals]

        range_assay_true = False
        verify_switch_over = False
        result = 0

        range_thresh = float(lot_file_thresh_block_vals["rangeThresh"])
        max_absolute_diff_range = float(lot_file_thresh_block_vals["maxAbsoluteDifferenceRangeAssays"])
        switchover_range = round(float(lot_file_thresh_block_vals["percentageAbsoluteSwitchoverRangeAssays"]), 1)

        high_assay_result = round(high_assay_result, 3)
        range_assay_result = round(range_assay_result, 3)

        if sense_switch == 1:
            if range_assay_result > range_thresh:
                verify_switch_over = True
            else:
                self.logging.error('Was supposed to choose Range Assay')

        elif sense_switch == 2:
            if high_assay_result > range_thresh:
                verify_switch_over = True
            else:
                self.logging.error('Was supposed to choose Range Assay')

        if verify_switch_over:
            if range_assay_result <= switchover_range:
                for val in range_optical_signals:
                    diff_in_range = abs(val - range_assay_result)
                    if round(diff_in_range, 1) <= round(max_absolute_diff_range, 1):
                        range_assay_true = True
                        result = range_assay_result
                        self.logging.info('Range assay Average Used as Result: {}'.format(range_assay_result))
            else:
                self.logging.error('Was supposed to choose Absolute')

        return range_assay_true, round(result, 3)

    def verify_quant_thresh_block_high_result(self, lot_file_thresh_block_vals,
                                              high_optical_signals, high_assay_result,
                                              range_assay_result):

        high_sensitivity_assay_chosen = False
        result = 0

        range_thresh = lot_file_thresh_block_vals[0]
        max_diff_high = lot_file_thresh_block_vals[1]

        range_assay_result = round(range_assay_result, 3)
        high_assay_result = round(high_assay_result, 3)

        self.logging.info('Range Assay Result from Test: {}'.format(range_assay_result))
        self.logging.info('High Assay Result from Test: {}'.format(high_assay_result))

        if not high_assay_result > range_thresh:
            for val in high_optical_signals:
                diff_in_high = abs(val - high_assay_result)
                if diff_in_high < max_diff_high:
                    high_sensitivity_assay_chosen = True
                    result = high_assay_result
                    self.logging.info('High Sensitivity Average Used as Result: {}'.format(result))
                else:
                    self.logging.error('ERROR: Assays are over max difference value.')
        else:
            self.logging.error('Was supposed to choose High Sensitivity Assay')

        return high_sensitivity_assay_chosen, result

    def verify_quant_thresh_block_range_result(self, lot_file_thresh_block_vals,
                                               range_optical_signals, high_assay_result,
                                               range_assay_result):

        range_assay_chosen = False
        result = 0

        range_thresh = lot_file_thresh_block_vals[0]
        max_diff_range = lot_file_thresh_block_vals[2]

        range_assay_result = round(range_assay_result, 3)
        high_assay_result = round(high_assay_result, 3)

        self.logging.info('Range Assay Result from Test: {}'.format(range_assay_result))
        self.logging.info('High Assay Result from Test: {}'.format(high_assay_result))

        if high_assay_result > range_thresh:
            for val in range_optical_signals:
                diff_in_range = abs(val - range_assay_result)
                if round(diff_in_range, 1) <= max_diff_range:
                    range_assay_chosen = True
                    result = range_assay_result
                    self.logging.info('Range result Used as Result: {}'.format(result))
                else:
                    self.logging.error('ERROR: Assays are over max difference value.')
        else:
            self.logging.error('Was supposed to choose Range Assay')

        return range_assay_chosen, result

    def get_spectro_corr_fluoro_corr(self, idx=1):
        get_spectro_fluoro_corr = r"Correction factor (\d+) = (\d+.\d*)"
        corr_factor = 0

        output = self.wait_for_serial_output(
            MEAS_STATE_IDLE,
            wrapped_command=application.spectro_get_fluoro_corr(idx),
            test_step=False,
            timeout=25
        )

        output_lines = output.replace("\r", "").split("\n")

        for line in output_lines:
            m = re.search(get_spectro_fluoro_corr, line)
            if m:
                corr_factor = float(m.group(2))

        return corr_factor

    @staticmethod
    def get_displayed_results_from_tr():
        """ Extract the result display parameters from result blocks.  """
        tr_file = TestResultList().get_last_result()
        result_block_numbers = tr_file.result_block_numbers

        displayed_assays = []

        for block_number in result_block_numbers:
            displayed_assays.append(tr_file.result_x_display_position(block_number=block_number))

        return displayed_assays

    def _verify_sample_type_and_error_code(self, error_code_expected, sample_type_expected):
        """ Print out the test result file and return sample type and error code
            :return: true if the sample type and error code match what was expected.
        """

        tr_file = TestResultList().get_last_result()
        error_code = tr_file.tst_error_code
        sample_type = tr_file.sample_type

        return error_code == int(error_code_expected) and sample_type == sample_type_expected

    @staticmethod
    def _verify_test_purpose_from_tr(expected_test_purpose):
        """ Print out the test result file and return sample type and error code
            :return: true if the sample type and error code match what was expected.
        """

        tr_file = TestResultList().get_last_result()
        test_purpose = tr_file.tst_purpose

        return test_purpose == expected_test_purpose

    def get_average_of_optical_signals(self, optical_signals, start=0, ):
        """
         Extract corrected optical signals and calculate the average.
        """

        optical_signal_list = []

        for idx in range(start, len(optical_signals)):
            optical_signal_params = optical_signals[idx]
            corrected_result_uut = optical_signal_params["corrected_signal"]

            optical_signal_list.append(corrected_result_uut)

        self.logging.info('Optical signals used in averaging: {}'.format(optical_signal_list))

        average_of_signals = sum(optical_signal_list) / len(optical_signal_list)

        return average_of_signals

    @staticmethod
    def qos_start_pos_correction(start_pos, left_edge):
        software_version = BaseTestCase.uut_meta.version.combined

        if software_version >= packaging.version.Version("1.25.0.RC0"):
            qos_start_pos = start_pos - left_edge
        else:
            qos_start_pos = start_pos
        return qos_start_pos

    @staticmethod
    def qos_stop_pos_correction(stop_pos, right_edge):
        software_version = BaseTestCase.uut_meta.version.combined

        if software_version >= packaging.version.Version("1.25.0.RC0"):
            qos_stop_pos = right_edge - stop_pos
        else:
            qos_stop_pos = stop_pos
        return qos_stop_pos

    @staticmethod
    def get_hct_comp_params_from_lot_file_for_assay(assay_index):
        """Open lot file and read out HCT compensation params values."""
        lf = LotFileFromDevice()
        lf.read_lot_file(wrapped_command="file lfopen {}".format(LOT_FILE))
        return lf.get_hct_compensation_params_from_lot_file_for_assay(assay_index)

    def calculate_compensation_factor(self, assay_comp_params, hct_value, sample_type):
        comp_params = assay_comp_params

        comp_factor = self.TQOSC.calculate_comp_factor(comp_params, hct_value, sample_type)

        return comp_factor

    @staticmethod
    def get_units_of_measurement_from_lot_file(lot_number=LOT_FILE):

        lot_number = str(lot_number)
        lf = LotFileFromDevice()
        lf.read_lot_file(wrapped_command="file lfopen {}".format(lot_number))

        units_of_measurement_from_lot_file = lf.get_unit_of_measurement_unit_block

        return units_of_measurement_from_lot_file

    @staticmethod
    def get_units_of_measurement_from_tr(block_number):

        tr_file = TestResultList().get_last_result()

        units_of_measurement_from_tr = tr_file.result_x_units_value_text(block_number=block_number)

        return units_of_measurement_from_tr

    def go_to_assay_list_page(self, assay_number):

        self.touch_ui_object(self.po.home_screen.settings_button)
        self.wait_for_serial_output(SETTINGS_SCREEN)

        self.touch_ui_object(self.po.settings_po.test_management)
        self.wait_for_serial_output(TEST_MANAGEMENT_GUI)

        self.touch_ui_object(self.po.settings_po.assay_units)
        self.wait_for_serial_output(ASSAY_LIST_GUI)

        if assay_number == 1:
            self.touch_ui_object(self.po.settings_po.assay_1)
        elif assay_number == 2:
            self.touch_ui_object(self.po.settings_po.assay_2)
        elif assay_number == 3:
            self.touch_ui_object(self.po.settings_po.assay_3)
        elif assay_number == 4:
            self.touch_ui_object(self.po.settings_po.assay_4)
        elif assay_number == 5:
            self.touch_ui_object(self.po.settings_po.assay_5)
        elif assay_number == 6:
            self.touch_ui_object(self.po.settings_po.assay_6)
        elif assay_number == 7:
            self.touch_ui_object(self.po.settings_po.assay_7)
        elif assay_number == 8:
            self.touch_ui_object(self.po.settings_po.assay_8)
        elif assay_number == 9:
            self.touch_ui_object(self.po.settings_po.assay_9)
        elif assay_number == 10:
            self.touch_ui_object(self.po.settings_po.assay_10)

        self.wait_for_serial_output(ASSAY_UNITS_GUI)

    def toggle_unit_display_state(self, unit_number):

        if unit_number == 1:
            self.touch_ui_object(self.po.settings_po.unit_1)
        elif unit_number == 2:
            self.touch_ui_object(self.po.settings_po.unit_2)
        elif unit_number == 3:
            self.touch_ui_object(self.po.settings_po.unit_3)
        elif unit_number == 4:
            self.touch_ui_object(self.po.settings_po.unit_4)
        elif unit_number == 5:
            self.touch_ui_object(self.po.settings_po.unit_5)
        elif unit_number == 6:
            self.touch_ui_object(self.po.settings_po.unit_6)

        self.touch_ui_object(self.po.shared_objects.done_button)
        self.wait_for_serial_output(UI_STRINGS.CONFIRM_ASSAY_UNITS_GUI)
        self.sleep(MINIMAL_PAUSE)
        self.touch_ui_object(self.po.settings_po.uom_confirm)
        self.wait_for_serial_output(ASSAY_LIST_GUI)

    @staticmethod
    def get_units_from_lot_file_with_lot_number(lot_number, assay_number='', unit_number='', displayed=False):

        lot_file = "{}.LCF".format(lot_number)
        unit_number = str(unit_number)
        assay_number = str(assay_number)
        lf = LotFileFromDevice()
        lf.read_lot_file(wrapped_command="file lfopen {}".format(lot_file))

        expected_units_from_lot_file = lf.get_uom_units_from_lot_file_using_assay_number(assay_number=assay_number,
                                                                                         unit_number=unit_number,
                                                                                         displayed=displayed)

        return expected_units_from_lot_file

    @staticmethod
    def get_qualitative_result_units_from_tr(block_number):

        tr_file = TestResultList().get_last_result()

        units_of_measurement_from_tr = tr_file.result_x_units_qualitative(block_number=block_number)

        return units_of_measurement_from_tr

    @classmethod
    def get_response_payload(cls, command):
        """
        Given a command, send it and parse the "x=y" string in the response
        @param command: str: command to send
        @return: the value set in the response
        """
        payload_data_pattern = r'RSP.*PAYLOAD\:\{.*=\s(.*)\}}.*'
        response = cls.wait_for_serial_output("STATUS:OK_STATUS", timeout=10, test_step=True,
                                              wrapped_command=command)
        assert response, 'ERROR: command failed'

        payload_data = re.search(payload_data_pattern, response)
        assert payload_data is not None, 'ERROR: cannot get response payload data for command: ' + command

        cls.logging.info('PAYLOAD: ' + str(payload_data.group(1)))
        return payload_data.group(1)

    @classmethod
    def spectro_self_tst_set_calibration(cls, parameter, value):
        """
        Set a single spectro calibration parameter
        @param parameter: str: parameter name (valid values in SPECTRO_CALIBRATION_KEYS)
        @param value: str|int: value
        @return: log str
        """
        cmd = "INS SPECTRO_SELF_TEST_SET_{} {}".format(parameter, value)
        return cls.wait_for_serial_output(OK_STATUS, wrapped_command=cmd, error_condition=ERROR)

    @classmethod
    def spectro_self_tst_get_calibration(cls, parameter):
        """
        Get a single spectro calibration parameter
        @param parameter: str: parameter name (valid values in SPECTRO_CALIBRATION_KEYS)
        @return: parameter value
        """
        cmd = "INS SPECTRO_SELF_TEST_GET_{}".format(parameter)
        return cls.get_response_payload(cmd)

    @classmethod
    def get_current_spectro_calibration(cls):
        """
        Retrieve all calibration parameters (SPECTRO_CALIBRATION_KEYS)
        @return: dict of parameter: values
        """
        values = {}
        for param in SPECTRO_CALIBRATION_KEYS:
            cal_type = type(SPECTRO_STANDARD_CALIBRATION[param])
            values[param] = cal_type(cls.spectro_self_tst_get_calibration(param))
        return values

    @classmethod
    def set_spectro_calibration(cls, calibration):
        """
        Set all calibration parameters (SPECTRO_CALIBRATION_KEYS)
        @param calibration: dict of parameter: values
        @return: None
        """
        current = cls.get_current_spectro_calibration()
        # If the new start is above the old end, then we need to reverse the order that we set these.
        if calibration["START_WAVELENGTH"] >= current["END_WAVELENGTH"]:
            order = reversed(SPECTRO_CALIBRATION_KEYS)
        else:
            order = SPECTRO_CALIBRATION_KEYS
        for param in order:
            if current[param] != calibration[param]:
                cls.spectro_self_tst_set_calibration(param, calibration[param])

    @classmethod
    def set_spectro_bias(cls, bias):
        cls.wait_for_serial_output(OK_STATUS,
                                   wrapped_command='INS SPECTRO_SELFTEST_OPTICALBIAS_SET {}'.format(bias),
                                   test_step=True)

    @classmethod
    def set_decimal_separator(cls, separator):
        """
        From home screen, set the decimal separator to be a comma or point, then return home
        @param: separator: str: 'comma' or 'point'
        @return: Serial log from when Done button pressed.  It'll be False if no confirmation modal presented (so number
        format is already set to desired option) or string if modal was presented (so separator has changed)
        """
        # Navigate to Number Format screen
        cls.touch_ui_object(cls.po.home_screen.settings_button)
        cls.wait_for_serial_output(SETTINGS_SCREEN, test_step=True)
        cls.touch_ui_object(cls.po.settings_po.settings_menu_admin.test_management)
        cls.wait_for_serial_output(TEST_MANAGEMENT_GUI, test_step=True)
        cls.touch_ui_object(cls.po.settings_po.setting_test_management.number_format_tm)
        cls.wait_for_serial_output(NUMBER_FORMAT_GUI, test_step=True)

        # Set decimal separator
        if separator.lower() == "comma":
            cls.touch_ui_object(cls.po.settings_po.setting_test_management.comma_separator)
        else:
            cls.touch_ui_object(cls.po.settings_po.setting_test_management.point_separator)
        cls.sleep(ANIM_MIN_WAIT)
        cls.touch_ui_object(cls.po.shared_objects.done_button)
        ser_out = cls.wait_for_serial_output(UI_STRINGS.NUMBER_FORMAT_CONFIRMATION_INDICATOR, test_step=False)
        if ser_out:
            cls.touch_ui_object(cls.po.settings_po.setting_test_management.confirm_num_format_button)
            cls.wait_for_serial_output(TEST_MANAGEMENT_GUI, test_step=True)

        # Return to home screen
        cls.touch_ui_object(cls.po.shared_objects.back_button)
        cls.wait_for_serial_output(SETTINGS_SCREEN)
        cls.touch_ui_object(cls.po.shared_objects.back_button)
        cls.wait_for_serial_output(HOME_SCREEN_INDICATOR)

        return ser_out

    @staticmethod
    def get_results_from_last_tr():
        """
        Extract the result values from last result.
        @return:  list of str: the standard quantitative values from each result block
        """
        tr_file = TestResultList().get_last_result()
        result_block_numbers = tr_file.result_block_numbers

        result_values = []
        for block_number in result_block_numbers:
            result_values.append(tr_file.result_x_quantitative_standard_value_text(block_number=block_number))

        return result_values

    @staticmethod
    def split_filename(filename):
        """
        Extract the file's name and extension from its full name.
        @param filename: str: Full name of the file including extension, e.g. 6001000.LCF
        @return: str, str: File Name, File extension e.g. 6001000 and .LCF
        """
        name, extension = filename.split(".")
        return name, "." + extension

    def copy_file(self, directory, file_to_copy, num_copies, filename_length=0, verify=True):
        """
        Copy a file whose name is a number N times.  This will copy a file from the given directory into the same
        directory, with an incremented number as its name.  E.g. the first copy of 6001000.LCF will be 6001001.LCF
        @param directory: str: The directory the files are in.
        @param file_to_copy: str: The full name of the file to copy, e.g. 00000644.MES
        @param num_copies: int: number of copies to make
        @param filename_length: int: The length of the filename without extension.  This is to pad the numbers out e.g.
                                    if this is 8, file name is 00000645.MES instead of 645.MES
        @param verify: bool: True to check each copied file is present in the directory.
        @return: None
        """
        copy_cmd = "FILE COPY " + file_to_copy + " {!s}"

        filename, file_extension = self.split_filename(file_to_copy)
        copied_file_list = []

        # Navigate to the directory
        self.file_dir(directory)

        for i in range(1, num_copies + 1):  # need the +1 as we start the loop at 1
            copy_file_number = int(filename) + i
            copy_filename = str(copy_file_number).zfill(filename_length) + file_extension
            self.wait_for_serial_output(wait_for_value=FILE_STATUS_OK_INDICATOR,
                                        wrapped_command=copy_cmd.format(copy_filename),
                                        timeout=20)
            copied_file_list.append(copy_filename)

        dir_list = self.file_dir(directory)

        if verify:
            for file in copied_file_list:
                assert file in dir_list, "{} {} was not copied".format(ASSERTION_ERROR, file)

    def extract_spectro_values_from_log(self, spectro_scan_log):
        """
        Given the serial log after a spectrometer scan command, extract the param and results values into a dictionary
        Log output example:
        Spectrometer scan Results

          numberOfSpectraAcquired       =  66
          beginPosition                 =  3500
          numberOfSteps                 =  66
          stepSize                      =  10
        @param spectro_scan_log: str: log with spectro scan information after command (SSC, SPSC, SPTM etc.)
        @return: dict: e.g. {'numberOfSpectraAcquired': 66, 'beginPosition': 3500, 'numberOfSteps': 66, 'stepSize': 10}
        """
        scan_results_pattern = r"\s+(?P<key>\w+\s+=\s+)(?P<value>-?\d+)"
        matches = re.findall(scan_results_pattern, str(spectro_scan_log))

        matches = [(match[0][:-3].strip(), int(match[1])) for match in matches]
        self.logging.info("*** Found Spectro Values:\n{}\n *** END VALUES ***".format(matches))
        return dict(matches[:-1])

    @classmethod
    def corrupt_file_data(cls, filename, position, value=None):
        """
        A helper to corrupt a file.
        Args:
             filename (str): The name of the file to be corrupted
             position (int): The relative position of the corrupted byte (1 - start, 2 - middle, 3 - end)
             value (optional int): The value that replaces the original byte in the file. If not provided the byte will
                                   be bit flipped (XOR with 0xff).
        """
        cls.logging.info('Corrupting file: {}'.format(filename))
        assert 3 >= position >= 1, "corrupt_file_data invalid position argument"
        # Open the file in binary read and write mode
        with open(filename, 'r+b') as f:
            # Move the pointer to the end to get the file size
            f.seek(0, 2)
            file_size = f.tell()
            # Calculate the position of the byte to corrupt
            if position == 1:
                corrupting_pos = 0
            elif position == 2:
                corrupting_pos = file_size // 2
            else:  # position == 3
                corrupting_pos = file_size - 1
            # Seek to the position
            f.seek(corrupting_pos)
            # Read the current byte at the position
            original_byte = f.read(1)
            if value:
                corrupted_byte = value.to_bytes(1, 'big')
            else:
                # Generate a new byte by flipping all bits of the original byte
                corrupted_byte = ord(original_byte) ^ 0xFF
                corrupted_byte = corrupted_byte.to_bytes(1, 'big')
            # Seek back to the position
            f.seek(corrupting_pos)
            # Write the corrupted byte back to the file
            f.write(corrupted_byte)
            cls.logging.info("Corrupted file {} at position {}".format(filename, corrupting_pos))

    @staticmethod
    def result_filename_from_tsn(tsn):
        """
        Given a test sequence number, return the filename of that test result.
        @param tsn: int, str: Test sequence number of the desired result
        @return: str: Filename of the test result e.g. TR_00345.dat
        """
        return "TR_{:05d}.dat".format(tsn)

    @classmethod
    def get_list_from_log(cls, pattern, log):
        """
        Find a list within a string and convert it to a List() object.
        @param pattern: str: regex pattern that will find the list in the log.  Must capture the list starting with [
                             and ending with] inclusive, e.g. "[1, 2, 3, 4, 5]"
        @param log: str: Log string in which to find the list data
        @return: list: list from log as a Python list, or empty list if not successful.
        """
        list_from_log_match = re.search(pattern, str(log))
        if list_from_log_match:
            list_from_log = list_from_log_match.group(1)
            cls.logging.info("Found list {}******** END LIST ********".format(list_from_log))
            try:
                list_as_list = eval(str(list_from_log))
                return list_as_list
            except NameError:
                cls.logging.info("{} is not a list".format(list_from_log))

        cls.logging.info("*** ERROR: Match not found in log:\n{}\n ******** END LOG ********".format(log))
        return []

    def get_serial_number(self):
        output = self.wait_for_serial_output("STATUS:OK_STATUS",
                                             timeout=5,
                                             wrapped_command="INS INS_SERIAL_NUM_GET")

        m = re.search(r'RSP:{TYPE:INS_SERIAL_NUM_GET, STATUS:OK_STATUS, PAYLOAD:{(.+?)}}', output)
        if m:
            return m.group(1)
        else:
            return ""

    def get_current_bias(self, mean_diff=False):
        """
        Return the bias calculated by the spectro self test
        @return: float: bias value, or -1 if bias wasn't found
        """
        auditlog_bias_final_regex = r"\| INFO \| SpectroST: MeanDiff: (\d+\.\d+), PlaqueCal: \d+, Bias: (\d.\d+)"
        audit_log = self.read_auditlog_file()
        auditlog_final_bias_match = self.find_str_in_audit_log_list(auditlog_bias_final_regex, audit_log,
                                                                    use_regexp=True)
        if auditlog_final_bias_match:
            if mean_diff:
                return float(auditlog_final_bias_match.group(1))
            else:
                return float(auditlog_final_bias_match.group(2))
        else:
            return -1

    @staticmethod
    def _retrieve_plaque_cal_mean_diff_bias(log, findall=False):
        """
        Retrieve the spectrometer plaque cal, mean diff and bias from a log
        @param log: str: log to search
        @param findall: bool: Default False. If True, returns all matches, in the order they appear in the log
        @return: Tuple of plaque cal, mean diff and bias (floats, or lists if findall is True)
        """
        """
        
        """
        plaque_pattern = r"(?<=PlaqueCal: )([\d.]*)"
        mean_diff_pattern = r"(?<=MeanDiff: )([\d.]*)"
        bias_pattern = r"SpectroST:.*Bias: ([\d.]*)"

        plaque_cal_matches = re.findall(plaque_pattern, log)
        mean_diff_matches = re.findall(mean_diff_pattern, log)
        bias_matches = re.findall(bias_pattern, log)

        if findall:
            plaque_cal = [float(x) for x in plaque_cal_matches]
            mean_diff = [float(x) for x in mean_diff_matches]
            bias = [float(x) for x in bias_matches]
        else:
            plaque_cal = float(plaque_cal_matches[0])
            mean_diff = float(mean_diff_matches[0])
            bias = float(bias_matches[0])

        return plaque_cal, mean_diff, bias

    def get_digipot_values(self):
        """
        Get all the piezo digipot settings
        @return: dict, with first index the channel (0-3) and second index the voltage points and also index DIGIVAL
                 which has the digipot setting
        """
        resp = self.wait_for_serial_output(OK_STATUS,
                                           wrapped_command="INS PCV_PRINT_ALL",
                                           test_step=True
                                           )
        piezo_settings = [{}, {}, {}, {}]
        for chan, point, volts in re.findall(RE_POINT_VOLTAGES, resp):
            piezo_settings[int(chan)][int(point)] = float(volts)
        for chan, digipot_value in re.findall(RE_DIGIVALS, resp):
            piezo_settings[int(chan)][DIGIPOT_VAL] = int(digipot_value)
        return piezo_settings

    def set_digival(self, digipot, channel_a, channel_b):
        """
        Set digipot settings for specified chip, first and second channels
        @param digipot: int: 0 for chip U3, 1 for chip U9, as per PCV_INIT
        @param channel_a: int: setting for first digipot on the chip
        @param channel_b: int: setting for second digipot on the chip
        @return: str log
        """
        return self.wait_for_serial_output(OK_STATUS,
                                           wrapped_command="INS PCV_INIT {} {} {}".format(digipot, channel_a,
                                                                                          channel_b))

    def set_piezo_voltage(self, channel, point, voltage):
        """
        Set calibration point for specified channel
        @param channel: int (0-3): channel to set
        @param point: int: point index to set
        @param voltage: float: voltage to set so
        @return: str log
        """
        return self.wait_for_serial_output(OK_STATUS,
                                           wrapped_command="INS PCVS {} {} {}".format(channel, point, voltage))

    def set_digipot_values(self, piezo_settings):
        """
        Sets all the piezo digipot settings
        @param piezo_settings: dict of digipot settings, same format as returned by get_digipot_values
        @return: None
        """
        self.set_digival(0, piezo_settings[0][DIGIPOT_VAL], piezo_settings[1][DIGIPOT_VAL])
        self.set_digival(1, piezo_settings[2][DIGIPOT_VAL], piezo_settings[3][DIGIPOT_VAL])
        for channel in range(NO_OF_CHANNELS):
            for point in range(NO_OF_POINTS):
                self.set_piezo_voltage(channel, point, piezo_settings[channel][point])

    @staticmethod
    def qc_scheme_1_code(test_type: TestType, level, production_number=1):
        """ Generate QC scheme 1 QC lot number based on level and test type
        :param test_type: TestType | int : test type
        :param level: int: QC level e.g. 1, 2 (1 = positive, 2 = negative)
        :param production_number: int: production number (default = 1)
        :return: str: QC scheme 1 lot number
        """

        # Fixed field values in QC scheme 1 lot number
        qc_type = 100
        spare_digits = 0
        return f"{qc_type:03}{production_number:07}{spare_digits:02}{test_type:03}{level}"
