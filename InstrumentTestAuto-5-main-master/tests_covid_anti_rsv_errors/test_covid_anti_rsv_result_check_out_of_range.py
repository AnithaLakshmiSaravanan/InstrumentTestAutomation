"""
This script checks if the Covid Antigen & RSV assay correctly identifies and handles scenarios where the measured
signals from the assay are outside the threshold range.
It specifically uses the RESULT_CHECK commands limits to
ensure the instrument can appropriately abort and report an error.
"""
from __future__ import absolute_import
from framework.assay_general.constants import ANIM_MIN_WAIT
from framework.immuno.base_test_covid_antigen_rsv import BaseTestCovidAntiRSV
from framework.immuno.immuno_constants import (SPSC_COMMAND_ACCEPTED, ERROR, ERROR_THRESH_CHECK_FAILED,
                                               QOS_OK_MESSAGE)

COVID_ANTI_RSV_RESULT_CHECK_LIMITS = 'covid_rsv_binaries/Master_Covid_Anti_RSV_1000243_result_check_limits.lct'


class TestCovidAntiRSVResultOutOfThresholdRange(BaseTestCovidAntiRSV):

    def run_covid_antigen_rsv_sequence_signal_out_of_threshold_range(self):
        self._simulate_fluid_mov_in_all_channels_to_target_a()

        self.wait_for_serial_output(SPSC_COMMAND_ACCEPTED,
                                    timeout=120,
                                    error_condition=ERROR,
                                    test_step=True)

        self._turn_on_covid_sample_leds()

        self.wait_for_serial_output(QOS_OK_MESSAGE,
                                    test_step=True,
                                    timeout=60)

        result = self.wait_for_serial_output(ERROR_THRESH_CHECK_FAILED,
                                             test_step=False,
                                             timeout=30)

        return result

    def test_covid_antigen_rsv_result_out_of_threshold_range(self):
        """
        Executes a simulated test to verify that the Covid antigen & RSV assay appropriately
         handles signals that are outside the defined threshold range.

         This test involves copying the modified lot file containing threshold limits and
         executing the antigen/RSV test sequence.
         If the measured signals exceed the limits using the RESULT_CHECK commands,
         the test should abort and indicate an error.

         The process can be summarised as follows:
             1. Ensure the lot file is correctly programmed.
             2. Initialize the testing environment without patient details.
             3. Run the antigen/RSV sequence and check for error signals.
             4. Validate that an error was detected and the test is marked invalid.
         """

        assert self.overwrite_and_program_new_lot_file(
            lct_file_path=COVID_ANTI_RSV_RESULT_CHECK_LIMITS), 'Error programming new tag.'

        self.logging.info('*** Test Start: Covid Antigen/RSV simulated smoke test')

        self.covid_antigen_rsv_setup_no_patient_details(sample='Nasal')

        verdict = self.run_covid_antigen_rsv_sequence_signal_out_of_threshold_range()

        self.sleep(ANIM_MIN_WAIT)

        self.clear_error_and_complete_to_end()

        assert verdict, 'FAIL: Error not detected or timeout is incorrect'

        assert self.is_last_test_invalid(), "Expected invalid test result"

        self.logging.info('*** Test Complete: Covid Antigen/RSV simulated smoke tests - RESULT CHECK out of range.')
