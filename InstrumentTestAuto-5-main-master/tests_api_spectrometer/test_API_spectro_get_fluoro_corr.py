"""
Created on 5 September 2019

@author: RIH

Check API implementation for IMMUNO SPECTRO_GET_FLUORO_CORR command

"""

from __future__ import absolute_import
from parameterized import parameterized
from framework.application import application
from tests_api.base_api_cmd import BaseClassApi


''' 
 (  test_purpose,
    test_condition,   cmd_args_write,   cmd_args_read,
    expected_resp_string,   expected_resp_data)
'''
PARAMS_LIST = [
        # Positive SPECTRO_GET_FLUORO_CORR cmd tests
        (   "happy path, write and read index 1 with integer value",
            "",   ("1", "1"),   "1",
            "OK_STATUS",   "PAYLOAD:{Correction factor 1 = 1.000000}", ),

        (   "happy path, write and read index 2 with integer value",
            "",   ("2", "1"),   "2",
            "OK_STATUS",   "PAYLOAD:{Correction factor 2 = 1.000000}", ),

        (   "happy path, write and read index 3 with integer value",
            "",   ("3", "1"),   "3",
            "OK_STATUS",   "PAYLOAD:{Correction factor 3 = 1.000000}", ),

        (   "happy path, write and read index 4 with integer value",
            "",   ("4", "1"),   "4",
            "OK_STATUS",   "PAYLOAD:{Correction factor 4 = 1.000000}", ),

        (   "happy path, write and read index 5 with integer value",
            "",   ("5", "1"),   "5",
            "OK_STATUS",   "PAYLOAD:{Correction factor 5 = 1.000000}", ),

        (   "happy path, write and read index 1 with float value",
            "",   ("1", "1.1111"),   "1",
            "OK_STATUS",   "PAYLOAD:{Correction factor 1 = 1.111100}", ),

        (   "happy path, write and read index 2 with float value",
            "",   ("2", "1.2222"),   "2",
            "OK_STATUS",   "PAYLOAD:{Correction factor 2 = 1.222200}", ),

        (   "happy path, write and read index 3 with float value",
            "",   ("3", "1.3333"),   "3",
            "OK_STATUS",   "PAYLOAD:{Correction factor 3 = 1.333300}", ),

        (   "happy path, write and read index 4 with float value",
            "",   ("4", "1.4444"),   "4",
            "OK_STATUS",   "PAYLOAD:{Correction factor 4 = 1.444400}", ),

        (   "happy path, write and read index 5 with float value",
            "",   ("5", "1.5555"),   "5",
            "OK_STATUS",   "PAYLOAD:{Correction factor 5 = 1.555500}", ),

        # Negative SPECTRO_GET_FLUORO_CORR cmd tests
        (   "invalid index, below lower limit",
            "",   ("1", "1"),   "0",
            "STATUS:ERROR_BAD_ARGS",   "", ),

        (   "invalid index, above upper limit",
            "",   ("1", "1"),   "6",
            "STATUS:ERROR_BAD_ARGS",   "", ),

        (   "missing index arg",
            "",   ("1", "1"),   "",
            "STATUS:ERROR_BAD_ARGS",   "", ),
    ]

class TestApiSpectroGetFlouroCorr(BaseClassApi):

    @parameterized.expand(PARAMS_LIST)
    def test_cmd_spectro_get_fluoro_corr(self, _test_purpose, _test_condition, cmd_args_write, cmd_args_read,
                                         expected_response_string, expected_data_string):

        # Execute precondition - set value of all channels to known value (one) and verify write was
        # successful by reading it back

        self.logging.info('TEST PRECONDITION : initialise store with a known value')
        for current_channel_index in range(1, 5):
            self.logging.info("Resetting current store: " + str(current_channel_index))
            self.wait_for_serial_output(
                "OK_STATUS",
                wrapped_command=application.spectro_set_fluoro_corr(current_channel_index, 1),
                test_step=False,
                error_condition="",
                timeout=25)
            
            self.wait_for_serial_output(
                "Correction factor " + str(current_channel_index) + " = 1.000000",
                wrapped_command=application.spectro_get_fluoro_corr(current_channel_index),
                test_step=False,
                error_condition="",
                timeout=25)

        self.logging.info('TEST STEP: write the data')
        self.wait_for_serial_output(
            "OK_STATUS",
            wrapped_command=application.spectro_set_fluoro_corr(*cmd_args_write),
            test_step=False,
            error_condition="",
            timeout=25)

        self.logging.info('TEST STEP: restart the instrument')
        self.restart_uut()

        # Execute command under test

        self.logging.info('TEST STEP: verify written value can be retrieved following power cycle')
        output = self.wait_for_serial_output(
            expected_response_string,
            wrapped_command=application.spectro_get_fluoro_corr(*cmd_args_read),
            test_step=False,
            error_condition="",
            timeout=25)

        self.logging.info('TEST STEP: verify response')
        self.logging.info(output)
        assert expected_response_string in output

        assert expected_data_string in output

