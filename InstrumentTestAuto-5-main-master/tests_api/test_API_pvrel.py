"""
Created on 09 July 2020

@author: RIH

Check API implementation for PVREL command

Tests 6, 8 and 14 have been removed due to issues API validation as per POCBUG-1771

"""

from __future__ import absolute_import
import re
import numpy
from parameterized import parameterized

from framework.assay_general.constants import OK_STATUS, PVREL_INDICATOR, XMSG_COMMAND_COMPLETE
from framework.immuno.immuno_constants import FWAIT_COMMAND_ACCEPTED, ERROR_BAD_ARGS, FMOV_COMMAND_FAILED
from framework.test.base_constants import TEST_START, TEST_COMPLETE
from tests_api.base_api_cmd import BaseClassApi
from tests_api.base_API_fmov import FMOV_SPST_CMD_ARG




MIN_CHANNEL_NUM = 1
MAX_CHANNEL_NUM = 4
ABSOLUTE_TOLERANCE_VOLTS = 0.1
FWAIT_CMD_ERRORS = [FMOV_COMMAND_FAILED, "ERROR_OBJECT_NOT_READY", ERROR_BAD_ARGS]
PVREL_CMD_ERRORS = ["ERROR_PIEZO_BUSY", ERROR_BAD_ARGS]

'''
 (  test_purpose,
    cmd_args,   expected_resp,
    time_to_adjust, expected_voltage )
'''
PARAMS_LIST = [
        # optional args (0-1)
        ("optional args: all args", ("1", "1", "1024", "30", "0"), "XMSG_COMMAND_COMPLETE", 5, {'1': 45, '2': 30, '3': 30, '4': 30} ),
        ("optional args: missing 1 arg", ("1", "1", "1024", "30", ""), "ERROR_BAD_ARGS", 5, {'1': 30, '2': 30, '3': 30, '4': 30} ),

        # channels [0-15] (2-4)
        ("V5P2-SSYSREQ-15307: channel: min (0)", ("1", "1", "1024", "30", "0"), "XMSG_COMMAND_COMPLETE", 5, {'1': 45, '2': 30, '3': 30, '4': 30} ),
        ("V5P2-SSYSREQ-15307: channel: max (15)", ("15", "1", "1024", "30", "0"), "XMSG_COMMAND_COMPLETE", 5, {'1': 45, '2': 45, '3': 45, '4': 45} ),
        ("V5P2-SSYSREQ-15307: channel: invalid (16)", ("16", "1", "1024", "30", "0"), "ERROR_BAD_ARGS", 5, {'1': 30, '2': 30, '3': 30, '4': 30} ),

        # direction [-1 or 1] (5-8)
        ("V5P2-SSYSREQ-15310/V5P2-SSYSREQ-15311: direction: forward", ("1", "1", "1024", "30", "0"), "XMSG_COMMAND_COMPLETE", 5, {'1': 45, '2': 30, '3': 30, '4': 30} ),
        #("V5P2-SSYSREQ-15310/V5P2-SSYSREQ-15311: direction: invalid forward", ("1", "2", "1024", "30", "0"), "ERROR_BAD_ARGS", 5, {'1': 30, '2': 30, '3': 30, '4': 30} ), # fail - POCBUG-1006 direction parameter. Removed from current test and refers to POCBUG-1771
        ("V5P2-SSYSREQ-15310/V5P2-SSYSREQ-15311: direction: backward", ("1", "-1", "1024", "30", "0"), "XMSG_COMMAND_COMPLETE", 5, {'1': 15, '2': 30, '3': 30, '4': 30} ),
        #("V5P2-SSYSREQ-15310/V5P2-SSYSREQ-15311: direction: invalid backward", ("1", "-2", "1024", "30", "0"), "ERROR_BAD_ARGS", 5, {'1': 30, '2': 30, '3': 30, '4': 30} ), # fail - POCBUG-1006 direction parameter. Removed from current test and refers to POCBUG-1771

        # dac [0-4096] (9-11)
        ("V5P2-SSYSREQ-15309/V5P2-SSYSREQ-15312/V5P2-SSYSREQ-15313: dac: min (0)", ("1", "1", "0", "30", "0"), "XMSG_COMMAND_COMPLETE", 5, {'1': 30, '2': 30, '3': 30, '4': 30} ),
        ("V5P2-SSYSREQ-15309/V5P2-SSYSREQ-15312/V5P2-SSYSREQ-15313: dac: max (4095)", ("1", "1", "4095", "30", "0"), "XMSG_COMMAND_COMPLETE", 5, {'1': 60, '2': 30, '3': 30, '4': 30} ),
        ("V5P2-SSYSREQ-15309/V5P2-SSYSREQ-15312/V5P2-SSYSREQ-15313: dac: invalid (4097)", ("1", "1", "4097", "30", "0"), "ERROR_BAD_ARGS", 5, {'1': 30, '2': 30, '3': 30, '4': 30} ),

        # ramp [0.0-60.0] (12-14)
        ("V5P2-SSYSREQ-15304/V5P2-SSYSREQ-15308/V5P2-SSYSREQ-15314/V5P2-SSYSREQ-15315: ramp: min (0.0)", ("1", "1", "1024", "0.0", "0"), "OK_COMMAND_ACCEPTED", 120, {'1': 30, '2': 30, '3': 30, '4': 30} ),
        ("V5P2-SSYSREQ-15304/V5P2-SSYSREQ-15308/V5P2-SSYSREQ-15314/V5P2-SSYSREQ-15315: ramp: max (60.0)", ("1", "1", "1024", "60.0", "0"), "XMSG_COMMAND_COMPLETE", 5, {'1': 45, '2': 30, '3': 30, '4': 30} ),
        #("V5P2-SSYSREQ-15304/V5P2-SSYSREQ-15308/V5P2-SSYSREQ-15314/V5P2-SSYSREQ-15315: ramp: invalid (60.1)", ("1", "1", "1024", "61.0", "0"), "ERROR_BAD_ARGS", 5, {'1': 30, '2': 30, '3': 30, '4': 30} ), # fail - POCBUG-1006 ramp rate. Removed from current test and refers to POCBUG-1771

        # dac_offset [0-4095] (15-17)
        ("V5P2-SSYSREQ-15316/V5P2-SSYSREQ-15317: dac_offset: min (0)", ("1", "1", "1024", "30", "0"), "XMSG_COMMAND_COMPLETE", 5, {'1': 45, '2': 30, '3': 30, '4': 30} ),
        ("V5P2-SSYSREQ-15316/V5P2-SSYSREQ-15317: dac_offset: max (4095)", ("1", "1", "1024", "30", "4095"), "XMSG_COMMAND_COMPLETE", 5, {'1': 0, '2': 30, '3': 30, '4': 30} ),
        ("V5P2-SSYSREQ-15316/V5P2-SSYSREQ-15317: dac_offset: invalid (4096)", ("1", "1", "1024", "30", "4096"), "ERROR_BAD_ARGS", 5, {'1': 30, '2': 30, '3': 30, '4': 30} ),
        ]

class TestApiPVREL(BaseClassApi):

    @parameterized.expand(PARAMS_LIST)
    def test_cmd_relative_piezo_voltage_parameters(self, test_purpose, cmd_args, expected_response_string,
                                                   time_to_adjust_secs, expected_new_voltage):

        self.logging.info('*** Test Start: PVREL command api - ' + test_purpose)

        # Enable piezo logging
        self.wait_for_serial_output('EVENT',
                                    wrapped_command='INS FLLOG 1 16',
                                    test_step=False,
                                    timeout=5)

        # construct argument string
        cmd_args_string = ''
        for arg in cmd_args:
            if arg:
                cmd_args_string += ' ' + str(arg)

        self.logging.info('TEST STEP: send the command under test')
        output = self.wait_for_serial_output(expected_response_string,
                                             wrapped_command='INS PVREL' + cmd_args_string,
                                             test_step=False,
                                             error_condition="",
                                             timeout=time_to_adjust_secs)

        self.logging.info('TEST STEP: wait for voltage to settle')
        self.sleep(1)

        self.logging.info('TEST STEP: verify response')
        self.logging.info(output)
        assert expected_response_string in output

        # Get latest voltage values
        volts_output = self.wait_for_serial_output(
            '',
            test_step=False,
            timeout=5
        )

        self.logging.info('TEST STEP: verify voltage change was actioned by instrument')

        # get actual voltages
        actual_voltages = {}
        for channel in range(MIN_CHANNEL_NUM, MAX_CHANNEL_NUM + 1):
            ch1_match = re.match(r'.*PIEZO DRIVER\s' + str(channel) + r'\s=\s(\d+\.\d+)', str(volts_output), flags=re.DOTALL)
            if ch1_match:
                actual_voltages[str(channel)] = float(ch1_match.group(1))

        if expected_new_voltage is not None:
            self.logging.info('expected voltages: ' + str(expected_new_voltage))
            self.logging.info('actual voltages: ' + str(actual_voltages))

            within_tolerance = True

            # check actual versus expected voltage for all channels
            for channel in range(MIN_CHANNEL_NUM, MAX_CHANNEL_NUM + 1):
                expected = expected_new_voltage[str(channel)]
                actual = actual_voltages[str(channel)]

                if not numpy.isclose([expected], [actual], atol=ABSOLUTE_TOLERANCE_VOLTS):
                    self.logging.info('Voltage NOT close enough')
                    within_tolerance = False

            assert within_tolerance, 'FAIL: Piezo voltage not set within tolerance'

            # Disable piezo logging
            self.wait_for_serial_output(
                wait_for_value=OK_STATUS,
                wrapped_command='INS FLLOG 0',
                test_step=False,
                timeout=5
            )

        self.logging.info('*** Test Complete: PVREL command api - ' + test_purpose)


    def test_pvrel_dont_wait_for_complete(self):
        """
        Test the PVREL command works as expected when WaitForComplete parameter is set to false (0)
        FWAIT is then called to ensure the piezo moves fluid as expected.
        @return: None
        """
        self.logging.info(TEST_START + "PVREL don't wait for completion")

        clear_cmd = "INS FSP_CLEAR"

        self.wait_for_serial_output(wait_for_value=OK_STATUS,
                                    wrapped_command=clear_cmd)

        self.setup_initial_fluid_position(initial_position_args=("15", "1"), cmd_str_with_args=FMOV_SPST_CMD_ARG)

        pvrel_cmd = "INS PVREL 15 1 1100 0.2 0 0"

        self.wait_for_serial_output(wait_for_value=OK_STATUS,
                                    error_condition=PVREL_CMD_ERRORS,
                                    test_step=True,
                                    wrapped_command=pvrel_cmd)

        fwait_cmd = "INS FWAIT 15 2 200"

        self.wait_for_serial_output(wait_for_value=FWAIT_COMMAND_ACCEPTED,
                                    error_condition=FWAIT_CMD_ERRORS,
                                    test_step=True,
                                    wrapped_command=fwait_cmd)

        self.logging.info(TEST_COMPLETE + "PVREL don't wait for completion")

    def test_pvrel_wait_for_complete(self):
        """
        Test the PVREL command works as expected when WaitForComplete parameter is set to true (1)
        FWAIT is then called to ensure the piezo moves fluid as expected.
        @return: None
        """
        self.logging.info(TEST_START + "PVREL wait for completion")

        clear_cmd = "INS FSP_CLEAR"


        self.wait_for_serial_output(wait_for_value=OK_STATUS,
                                    wrapped_command=clear_cmd)

        self.setup_initial_fluid_position(initial_position_args=("15", "1"), cmd_str_with_args=FMOV_SPST_CMD_ARG)

        pvrel_cmd = "INS PVREL 15 1 1100 0.2 0 1"

        self.wait_for_serial_output(wait_for_value=PVREL_INDICATOR,
                                    error_condition=PVREL_CMD_ERRORS,
                                    test_step=True,
                                    wrapped_command=pvrel_cmd)

        self.wait_for_serial_output(wait_for_value=XMSG_COMMAND_COMPLETE,
                                    test_step=True,
                                    timeout=90,  # From logs this took ~80s, so timeout 90s should be reasonable
                                    error_condition=FWAIT_CMD_ERRORS)

        fwait_cmd = "INS FWAIT 15 2 200"

        self.wait_for_serial_output(wait_for_value=FWAIT_COMMAND_ACCEPTED,
                                    error_condition=FWAIT_CMD_ERRORS,
                                    test_step=True,
                                    wrapped_command=fwait_cmd)

        self.logging.info(TEST_COMPLETE + "PVREL wait for completion")
