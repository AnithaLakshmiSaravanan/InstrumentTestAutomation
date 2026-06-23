'''
Created on 10 September 2019

@author: RIH

Check API implementation for IMMUNO OPTICAL_SIGNAL_CORRECT command

'''

from __future__ import absolute_import
from parameterized import parameterized
from framework.application import application
from tests_api.base_api_cmd import BaseClassApi


''' 
 (  test_purpose,  test_condition,
    cmd_args_write_to_store,   cmd_args_set_correction,   expected_resp )
'''
PARAMS_LIST = [
        # Positive OPTICAL_SIGNAL_CORRECT cmd tests
        (   "happy path, set channel 1",   "",
            ("1", "1.1111"),   ("1", "1", "0"),   "OK_STATUS", ),

        (   "happy path, set channel 2",   "",
            ("1", "1.2222"),   ("2", "1", "0"),   "OK_STATUS", ),

        (   "happy path, set channel 3",   "",
            ("1", "1.3333"),   ("3", "1", "0"),   "OK_STATUS", ),

        (   "happy path, set channel 4",   "",
            ("1", "1.4444"),   ("4", "1", "0"),   "OK_STATUS", ),

        (   "happy path, set to fluoro correction index 1",   "",
            ("1", "1.1111"),   ("1", "1", "0"),   "OK_STATUS", ),

        (   "happy path, set to fluoro correction index 2",   "",
            ("2", "1.2222"),   ("1", "2", "0"),   "OK_STATUS", ),

        (   "happy path, set to fluoro correction index 3",   "",
            ("3", "1.3333"),   ("1", "3", "0"),   "OK_STATUS", ),

        (   "happy path, set to fluoro correction index 4",   "",
            ("4", "1.4444"),   ("1", "4", "0"),   "OK_STATUS", ),

        (   "happy path, set to fluoro correction index 5",   "",
            ("5", "1.5555"),   ("1", "5", "0"),   "OK_STATUS", ),

        (   "happy path, set wavelength band yellow green",   "",
            ("1", "1.1111"),   ("1", "1", "0"),   "OK_STATUS", ),

        (   "happy path, set wavelength band red",   "",
            ("1", "1.1111"),   ("1", "1", "1"),   "OK_STATUS", ),

        # Negative OPTICAL_SIGNAL_CORRECT cmd tests
        (   "invalid channel, below lower limit",   "",
            ("1", "1.1111"),   ("0", "1", "1"),   "BAD_ARGS", ),

        (   "invalid channel, above upper limit",   "",
            ("1", "1.1111"),   ("5", "1", "1"),   "BAD_ARGS", ),

        (   "invalid fluoro correction index 0",   "",
            ("1", "1.1111"),   ("1", "0", "0"),   "BAD_ARGS", ),

        (   "invalid fluoro correction index 6",   "",
            ("1", "1.1111"),   ("1", "6", "0"),   "BAD_ARGS", ),

        (   "invalid wavelength band 4",   "",
            ("1", "1.1111"),   ("1", "1", "4"),   "BAD_ARGS", ),

        (   "missing args",   "",
            ("1", "1.1111"),   ("", "", ""),   "BAD_ARGS", ),
    ]

class TestApiOpticalSignalCorrect(BaseClassApi):
    
    @parameterized.expand(PARAMS_LIST)
    def test_cmd_spectro_set_fluoro_corr(self, _test_purpose, _test_condition, cmd_args_write_to_store,
                                         cmd_args_set_correction, expected_response_string):

        # Execute precondition - set value of all channels to known value (one) and verify write was
        # successful by reading it back

        self.logging.info('TEST PRECONDITION : initialise store with default value')
        for current_channel_index in range(1, 5):
            self.wait_for_serial_output(
                "OK_STATUS",
                wrapped_command=application.spectro_set_fluoro_corr(current_channel_index, 1),
                test_step=False,
                error_condition="",
                timeout=25
            )
            
            self.wait_for_serial_output(
                "Correction factor " + str(current_channel_index) + " = 1.000000",
                wrapped_command=application.spectro_get_fluoro_corr(current_channel_index),
                test_step=False,
                error_condition="",
                timeout=25
            )

        self.logging.info('TEST STEP: write the data to the store')
        self.wait_for_serial_output(
            "OK_STATUS",
            wrapped_command=application.spectro_set_fluoro_corr(*cmd_args_write_to_store),
            test_step=False,
            error_condition="",
            timeout=25
        )

        self.logging.info('TEST STEP: restart the instrument')
        self.restart_uut()

        # Execute command under test

        self.logging.info('TEST STEP: verify use of stored value')
        output = self.wait_for_serial_output(
            expected_response_string,
            wrapped_command=application.optical_signal_correct(*cmd_args_set_correction),
            test_step=False,
            error_condition="",
            timeout=25
        )

        self.logging.info('TEST STEP: verify response')
        self.logging.info(output)

        assert expected_response_string in output

