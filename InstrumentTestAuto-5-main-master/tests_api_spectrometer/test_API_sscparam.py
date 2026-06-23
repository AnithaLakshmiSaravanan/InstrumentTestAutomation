"""
Created on 26 May 2020

@author: RIH

Check API implementation for SSCPARAM command

"""

from __future__ import absolute_import
from parameterized import parameterized
from tests_api.base_api_cmd import BaseClassApi

class TestApiSscparam(BaseClassApi):

    @parameterized.expand([

        # Positive SSCPARAM cmd tests
        # Removed, pending fix of POCBUG-1001
        # (
        #         "happy path, no options provided",
        #         ("", "", "", "", "", "", "", ""),
        #         "OK_STATUS",
        # ),
        (
                "happy path, optional arg index 0",
                ("0", "50", "2", "52", "2", "515", "530", "1"),
                "OK_STATUS",
        ),
        (
                "happy path, optional arg index 1",
                ("1", "50", "2", "52", "2", "515", "530", "1"),
                "OK_STATUS",
        ),
        (
                "happy path, optional arg index 2",
                ("2", "50", "2", "52", "2", "515", "530", "1"),
                "OK_STATUS",
        ),
        (
                "happy path, minimal integration time",
                ("2", "1", "2", "52", "2", "515", "530", "1"),
                "OK_STATUS",
        ),
        (
                "happy path, maximum integration time",
                ("2", "200", "2", "52", "2", "515", "530", "1"),
                "OK_STATUS",
        ),
        (
                "happy path, minimum delay time",
                ("0", "200", "0", "52", "2", "515", "530", "1"),
                "OK_STATUS",
        ),
        (
                "happy path, maximum delay time",
                ("0", "200", "100000", "52", "2", "515", "530", "1"),
                "OK_STATUS",
        ),
        (
                "happy path, minimum excitation time",
                ("0", "200", "100000", "0", "2", "515", "530", "1"),
                "OK_STATUS",
        ),
        (
                "happy path, maximum excitation time",
                ("0", "200", "100000", "100000", "2", "515", "530", "1"),
                "OK_STATUS",
        ),
        (
                "happy path, excitation mode 0",
                ("0", "200", "100000", "0", "0", "515", "530", "1"),
                "OK_STATUS",
        ),
        (
                "happy path, excitation mode 1",
                ("0", "200", "100000", "0", "1", "515", "530", "1"),
                "OK_STATUS",
        ),
        (
                "happy path, excitation mode 2",
                ("0", "200", "100000", "0", "2", "515", "530", "1"),
                "OK_STATUS",
        ),
        (
                "happy path, excitation mode 3",
                ("0", "200", "100000", "0", "3", "515", "530", "1"),
                "OK_STATUS",
        ),
        (
                "happy path, minimum wavelength min",
                ("0", "200", "100000", "0", "3", "500", "530", "1"),
                "OK_STATUS",
        ),
        (
                "happy path, maximum wavelength min",
                ("0", "200", "100000", "0", "3", "650", "650", "1"),
                "OK_STATUS",
        ),
        (
                "happy path, minimum wavelength max",
                ("0", "200", "100000", "0", "3", "500", "500", "1"),
                "OK_STATUS",
        ),
        (
                "happy path, maximum wavelength max",
                ("0", "200", "100000", "0", "3", "515", "650", "1"),
                "OK_STATUS",
        ),
        (
                "happy path, no dark current measurement",
                ("0", "200", "100000", "0", "3", "515", "530", "0"),
                "OK_STATUS",
        ),
        (
                "happy path, dark current enabled",
                ("0", "200", "100000", "0", "3", "515", "530", "1"),
                "OK_STATUS",
        ),


        # Negative SSCPARAM cmd tests
        (
                "index 0, invalid index",
                ("3", "50", "2", "52", "2", "515", "530", "1"),
                "ERROR_BAD_ARGS",
        ),
        # Removed, pending fix of POCBUG - 1001
        # (
        #         "index 0, invalid integration time below minimum",
        #         ("0", "0", "2", "52", "2", "515", "530", "1"),
        #         "ERROR_BAD_ARGS",
        # ),
        (
                "index 0, invalid integration time above maximum",
                ("0", "201", "2", "52", "2", "515", "530", "1"),
                "ERROR_BAD_ARGS",
        ),
        (
                "delay time exceeded",
                ("0", "200", "100001", "52", "2", "515", "530", "1"),
                "ERROR_BAD_ARGS",
        ),
        (
                "invalid excitation mode",
                ("0", "200", "100000", "0", "4", "515", "530", "1"),
                "ERROR_BAD_ARGS",
        ),
        # Removed, pending fix of POCBUG - 1001
        # (
        #         "invalid min wavelength below minimum",
        #         ("0", "200", "100000", "0", "3", "499", "650", "1"),
        #         "ERROR_BAD_ARGS",
        # ),
        (
                "invalid min wavelength above maximum",
                ("0", "200", "100000", "0", "3", "651", "650", "1"),
                "ERROR_BAD_ARGS",
        ),
        # Removed, pending fix of POCBUG - 1001
        # (
        #         "invalid max wavelength above maximum",
        #         ("0", "200", "100000", "0", "3", "515", "651", "1"),
        #         "ERROR_BAD_ARGS",
        # ),
        (
                "invalid max wavelength below minimum",
                ("0", "200", "100000", "0", "3", "515", "499", "1"),
                "ERROR_BAD_ARGS",
        ),
        # Removed, pending fix of POCBUG - 1001
        # (
        #         "invalid dark current option",
        #         ("0", "200", "100000", "0", "3", "515", "530", "2"),
        #         "ERROR_BAD_ARGS",
        # ),

    ])
    def test_cmd_spectrometer_scan_measurement_parameters(self, _test_purpose, cmd_args,
                                         expected_response_string):

        # construct argument string
        cmd_args_string = ''
        for arg in cmd_args:
            if arg:
                cmd_args_string += ' ' + str(arg)

        self.logging.info('TEST STEP: send the command under test')
        output = self.wait_for_serial_output(
            expected_response_string,
            wrapped_command='INS SSCPARAM ' + cmd_args_string,
            test_step=False,
            error_condition="",
            timeout=5
        )

        self.logging.info('TEST STEP: verify response')
        self.logging.info(output)
        assert expected_response_string in output
