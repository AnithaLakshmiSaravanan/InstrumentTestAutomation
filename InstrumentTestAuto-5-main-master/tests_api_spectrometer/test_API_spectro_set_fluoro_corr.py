'''
Created on 4 September 2019

@author: RIH

Check API implementation for IMMUNO SPECTRO_SET_FLUORO_CORR command

'''

from __future__ import absolute_import
from parameterized import parameterized
from framework.application import application
from tests_api.base_api_cmd import BaseClassApi


''' 
 (  test_purpose,  
    test_condition,   cmd_args,   expected_string )
'''
PARAMS_LIST = [
    # Positive SPECTRO_SET_FLUORO_CORR cmd tests

    (   "happy path, index 1 with integer value",
        "",   ("1", "2"),   "OK_STATUS" ),

    (   "happy path, index 2 with integer value",
        "",   ("2", "2"),   "OK_STATUS" ),

    (   "happy path, index 3 with integer value",
        "",   ("3", "2"),   "OK_STATUS" ),

    (   "happy path, index 4 with integer value",
        "",   ("4", "2"),   "OK_STATUS" ),

    (   "happy path, index 5 with integer value",
        "",   ("5", "2"),   "OK_STATUS" ),

    (   "happy path, index 1 with float value",
        "",   ("1", "1.1111"),   "OK_STATUS" ),

    (   "happy path, index 2 with float value",
        "",   ("2", "1.1111"),   "OK_STATUS" ),

    (   "happy path, index 3 with float value",
        "",   ("3", "1.1111"),   "OK_STATUS" ),

    (   "happy path, index 4 with float value",
        "",   ("4", "1.1111"),   "OK_STATUS" ),

    (   "happy path, index 5 with float value",
        "",   ("5", "1.1111"),   "OK_STATUS" ),

    (   "happy path, index 1 with max float value",
        "",   ("1", "2.0"),   "OK_STATUS" ),

    (   "happy path, index 1 with min float value",
        "",   ("1", "0.5"),   "OK_STATUS" ),


    # Negative AOS SPECTRO_SET_FLUORO_CORR tests
    (   "invalid index, below lower limit",
        "",   ("0", "1"),   "STATUS:ERROR_BAD_ARGS" ),

    (   "invalid index, above upper limit",
        "",   ("6", "1"),   "STATUS:ERROR_BAD_ARGS" ),

    (   "invalid value of zero",
        "",   ("1", "0"),   "STATUS:ERROR_BAD_ARGS" ),

    (   "invalid max float value",
        "",   ("1", "2.1"),   "STATUS:ERROR_BAD_ARGS" ),

    (   "invalid min float value",
        "",   ("1", "0.1"),   "STATUS:ERROR_BAD_ARGS" ),

    (   "missing index arg",
        "",   ("", "1"),   "STATUS:ERROR_BAD_ARGS" ),

    (   "missing value arg",
        "",   ("1", ""),   "STATUS:ERROR_BAD_ARGS" ),

    (   "missing args",
        "",   ("", ""),   "STATUS:ERROR_BAD_ARGS" )]

class TestApiSpectroSetFlouroCorr(BaseClassApi):

    @parameterized.expand(PARAMS_LIST)
    def test_cmd_spectro_set_fluoro_corr(self, _test_purpose, _test_condition, cmd_args, expected_string):

        # Execute precondition - set value of all channels to known value (one) and check write was successful by reading it back

        self.logging.info('TEST PRECONDITION : initialise store with a known value')
        for current_channel_index in range(1,5):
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

        # Execute command under test

        self.logging.info('TEST STEP: write the data')
        output = self.wait_for_serial_output(
            expected_string,
            wrapped_command=application.spectro_set_fluoro_corr(*cmd_args),
            test_step=False,
            error_condition="",
            timeout=25
        )

        self.logging.info('TEST STEP: verify response')
        self.logging.info(output)
        assert expected_string in output
