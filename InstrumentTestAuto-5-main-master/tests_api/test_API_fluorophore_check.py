'''
Created on 13 September 2019

@author: RIH

Check API implementation for IMMUNO FLUOROPHORE_CHECK command

'''

from __future__ import absolute_import
from parameterized import parameterized
from framework.application import application
from tests_api.base_api_cmd import BaseClassApi

WAIT_FOR_INSTRUMENT_STARTUP_SECS = 20

''' 
 (  test_purpose,  
    test_condition,   cmd_args,   expected_string )
'''
PARAMS_LIST = [
    # Positive FLUOROPHORE_CHECK cmd tests, including TC-640
    (   "TC 640 happy path with mandatory args",
        "",   ("0", "525.0", "525.0", "0.0", "16000.0"),    "STATUS:OK_STATUS" ),
     
    (   "TC 640 min threshold negative float",
        "",   ("0", "525.0", "525.0", "-160000000.12345", "16000.0"),   "STATUS:OK_STATUS" ),

    (   "TC 640 max threshold float",
        "",   ("0", "525.0", "525.0", "0.0", "160000000.12345"),   "STATUS:OK_STATUS" ),

    (   "TC 640 happy path with optional startPosition/endPosition args",
        "",   ("0", "525.0", "525.0", "0.0", "16000.0", "920", "1700"),   "STATUS:OK_STATUS" ),

    # Negative FLUOROPHORE_CHECK cmd tests, including TC-641
    (   "missing args",
        "",   ("", "", "", "", ""),   "STATUS:ERROR_BAD_ARGS" ),

    (   "TC 641 threshold check out of range",
        "",   ("0", "525.0", "525.0", "0.0", "0.0"),   "STATUS:ERROR_THRESH_CHECK_FAILED" ),

    (   "TC 641 invalid channel",
        "",   ("1", "525.0", "525.0", "0.0", "16000.0"),   "STATUS:ERROR_NO_DATA_SUPPLIED" ),

    (   "TC 641 start wavelength out of instrument range",
        "",   ("0", "390.0", "530.0", "0.0", "16000.0"),   "STATUS:ERROR_BAD_ARGS" ),

    (   "TC 641 end wavelength out of instrument range",
        "",   ("0", "525.0", "900.0", "0.0", "16000.0"),   "STATUS:ERROR_BAD_ARGS" ),

    (   "TC 641 start wavelength out of measurement range",
        "",   ("0", "515.0", "550.0", "0.0", "16000.0"),   "STATUS:ERROR_SPECTROMETER_INVALID_WAVELENGTH" ),

    (   "TC 641 end wavelength out of measurement range",
        "",   ("0", "550.0", "600.0", "0.0", "16000.0"),   "STATUS:ERROR_SPECTROMETER_INVALID_WAVELENGTH" ),

    (   "TC 641 start position greater than end position",
        "",   ("0", "525.0", "525.0", "0.0", "16000.0", "4000", "0"),   "STATUS:ERROR_BAD_ARGS" ),

    (   "TC 641 start position out of range",
        "",   ("0", "525.0", "525.0", "0.0", "16000.0", "9000", "1700"),   "STATUS:ERROR_BAD_ARGS" ),

    (   "TC 641 start position out of range and greater than end position",
        "",   ("0", "525.0", "525.0", "0.0", "16000.0", "9000", "0"),   "STATUS:ERROR_BAD_ARGS" ),

    (   "TC 641 end position out of range",
        "",   ("0", "525.0", "525.0", "0.0", "16000.0", "0", "6000"),   "STATUS:ERROR_BAD_ARGS" ),

    (   "TC 641 unpaired startPosition/endPosition args",
        "",   ("0", "525.0", "525.0", "0.0", "16000.0", "920"),   "STATUS:ERROR_BAD_ARGS" ),

    (   "missing precondition",
        "omit_precondition",   ("0", "525.0", "550.0", "0.0", "16000.0"),   "STATUS:ERROR_NO_DATA_SUPPLIED" ),

    (   "missing sscparam precondition",
        "omit_sscparam",   ("0", "525.0", "550.0", "0.0", "16000.0"),   "STATUS:ERROR_SPECTROMETER_INVALID_WAVELENGTH" ),

    (   "missing spsc precondition",
        "omit_spsc",   ("0", "525.0", "550.0", "0.0", "16000.0"),   "STATUS:ERROR_NO_DATA_SUPPLIED" )]


class TestApiFlourophoreCheck(BaseClassApi):
    def setup(self):
        '''Always run once per module at the start'''
        super(TestApiFlourophoreCheck, self).setup()
        self.sleep(WAIT_FOR_INSTRUMENT_STARTUP_SECS)


    @parameterized.expand(PARAMS_LIST)
    def test_cmd_fluorophore_check(self, _test_purpose, test_condition, cmd_args, expected_string):

        self.disable_led_check()
        # Execute preconditions

        if test_condition != "omit_precondition":
            if test_condition != "omit_sscparam":
                self.wait_for_serial_output(
                    "STATUS:OK_STATUS",
                    wrapped_command=application.spectrometer_scan_measurement_parameters(index_number=0,
                                                                                         integration_time=50,
                                                                                         delay_time=2000,
                                                                                         excitation_time=50000,
                                                                                         excitation_mode=2,
                                                                                         wavelength_min=525,
                                                                                         wavelength_max=550),
                    test_step=False,
                    error_condition="",
                    timeout=25
                )

            if test_condition != "omit_spsc":
                self.wait_for_serial_output(
                    "NAME:XMSG_COMMAND_COMPLETE",
                    wrapped_command=application.scan_spectrometer_channel(channel=0, wet_scan=0,
                                                                          step_size=5, spectra_per_position=1),
                    test_step=False,
                    error_condition="",
                    timeout=25
                )

        # Execute command under test

        output = self.wait_for_serial_output(
            expected_string,
            wrapped_command=application.fluorophore_check(*cmd_args),
            test_step=False,
            error_condition="",
            timeout=25
        )

        self.logging.info(output)
        assert expected_string in output
