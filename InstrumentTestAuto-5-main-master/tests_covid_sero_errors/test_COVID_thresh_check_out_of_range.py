'''
Created on 30th April 2020

Test for COVID Serology assay - Using Capillary sample type.

This test verifies that when the final signal from all channels is outside
of the limits specified in the THRESH_CHECK command in the script then
the instrument should display an error and abort the test.

The lot file has been changed in the lot calibration tag generator tool
under Script tab for the result check command from THRESH_CHECK 0 557 563 0 1000;
to RESULT_CHECK x 557 563 -1500 15000; for all channels
to account for a more varied range of signal from on strip LEDs.
However in this test the original THRESH_CHECK limits are used to force this
thresh check error - THRESH_CHECK x 557 563 -1500 15000;.

Ref: S-RD-DOUT-00230 SARS-CoV-2 Ab Assay Proc Spec

@author: TP
'''

from __future__ import absolute_import
from framework.assay_general.constants import ANIM_MIN_WAIT, WHOLE_BLOOD_FILTER
from framework.immuno.base_test_covid_sero import BaseTestCovidSero
from framework.immuno.immuno_constants import (SPSC_COMMAND_ACCEPTED, ERROR,
                                               ERROR_THRESH_CHECK_FAILED,
                                               QOS_COMMAND)

COVID_SERO_MOD_THRESH_LIMITS_FILE1 = 'covid_binaries/covid_sero/Master_Covid_Sero_1000243_thresh_check_limits_mod.lct'


class TestCovidSeroResultOutOfThresholdRange(BaseTestCovidSero):

    def run_covid_sequence_signal_out_of_threshold_range(self):
        self.wait_for_serial_output(SPSC_COMMAND_ACCEPTED,
                                    timeout=240,
                                    error_condition=ERROR)

        self._turn_on_covid_sample_leds()

        self.wait_for_serial_output(QOS_COMMAND,
                                    test_step=False,
                                    timeout=60)

        result = self.wait_for_serial_output(ERROR_THRESH_CHECK_FAILED,
                                             test_step=False,
                                             timeout=30)

        return result


    def test_Covid_Sero_result_out_of_threshold_range(self):
        '''Covid Serology simulated smoke tests, signals from channels are out of threshold range.

            This test steps through the serology process to the point of
            comparing the final signals from all channels to the threshold
            specified in the lot file and aborts the test when out of range.

            The Test requires an instrumented device and strip.

            The strip detect sample detect and fluid detect points are controlled
            via the Pi breakout, the Strip used has a scanned image of the strip
            for edge detect and a barcode for the read.

            The UI is driven via the console touch command.

            This test could be read as::
                Given the UUT is ready to measure serology
                When a sample is applied
                When the door is closed 
                When the fluid detects are triggered 
                When a suitable illumination profile is given
                When the optical signal has been measured
                Then the signals are compared to the threshold
                specified in the thresh_check command
                and throws an error when the signal is out of range.

        '''

        # Copy the appropriate Lot file from those available.
        assert self.overwrite_and_program_new_lot_file(
            lct_file_path=COVID_SERO_MOD_THRESH_LIMITS_FILE1), 'Error programming new tag.'

        self.logging.info(
            '*** Test Start: Covid serology simulated system test - RESULT CHECK out of range.')

        self.covid_sero_setup_no_patient_details(sample='Capillary', ohct_filter=WHOLE_BLOOD_FILTER)

        verdict = self.run_covid_sequence_signal_out_of_threshold_range()

        self.sleep(ANIM_MIN_WAIT)

        self.clear_error_and_complete_to_end()

        assert verdict, 'ERROR: Error not detected or timeout is incorrect'

        assert self.is_last_test_invalid(), "Expected invalid test result"

        self.logging.info(
            '*** Test Complete: Covid serology simulated smoke tests - RESULT CHECK out of range.')
