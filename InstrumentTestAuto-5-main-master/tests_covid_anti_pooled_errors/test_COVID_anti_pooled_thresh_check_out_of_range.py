"""
This script checks if the Covid Pooled Antigen assay correctly identifies and handles scenarios where the measured
signals from the assay are outside the defined limits.
It specifically uses the THRESH_CHECK command's limits to
ensure the instrument can appropriately abort and report an error.
"""

from __future__ import absolute_import
from framework.assay_general.constants import ANIM_MIN_WAIT
from framework.immuno.base_test_covid_antigen_pooled import BaseTestCovidAntiPooled
from framework.immuno.immuno_constants import SPSC_COMMAND_ACCEPTED, ERROR, ERROR_THRESH_CHECK_FAILED

COVID_ANTI_POOLED_MOD_THRESH_LIMITS = 'covid_binaries/covid_anti_pooled/Master_Covid_Anti_Pooled_1000243_thresh_check_limits_mod.lct'


class TestCovidAntiPooledResultOutOfThresholdRange(BaseTestCovidAntiPooled):

    def run_covid_antigen_sequence_signal_out_of_threshold_range(self):
        """
        Executes the Covid pooled antigen sequence and checks if the final signals are
        outside the predefined threshold limits.

        Returns:
            bool: True if the error signal indicating a threshold check failure is received,
            otherwise False.
        """
        self.wait_for_serial_output(SPSC_COMMAND_ACCEPTED,
                                    timeout=240,
                                    error_condition=ERROR)

        self._turn_on_covid_sample_leds()

        result = self.wait_for_serial_output(ERROR_THRESH_CHECK_FAILED,
                                             test_step=False,
                                             timeout=60)

        return result

    def test_Covid_Anti_pooled_result_out_of_threshold_range(self):
        """
        Executes a simulated test to verify that the Covid pooled antigen assay appropriately
         handles signals that are outside the defined threshold range.

         This test involves copying the modified lot file containing threshold limits and
         executing the antigen test sequence.
         If the measured signals exceed the limits,
         the test should abort and indicate an error.

         The process can be summarised as follows:
             1. Ensure the lot file is correctly programmed.
             2. Initialize the testing environment without patient details.
             3. Run the antigen sequence and check for error signals.
             4. Validate that an error was detected and the test is marked invalid.
         """

        # Copy the appropriate Lot file from those available.
        assert self.overwrite_and_program_new_lot_file(
            lct_file_path=COVID_ANTI_POOLED_MOD_THRESH_LIMITS), 'Error programming new tag.'

        self.logging.info(
            '*** Test Start: Covid antigen pooled simulated system test - RESULT CHECK out of range.')

        self.covid_pooled_antigen_setup_no_patient_details(num_of_patients_to_add=2)

        verdict = self.run_covid_antigen_sequence_signal_out_of_threshold_range()

        self.sleep(ANIM_MIN_WAIT)

        self.clear_error_and_complete_to_end()

        assert verdict, 'ERROR: Error not detected or timeout is incorrect'

        assert self.is_last_test_invalid(), "Expected invalid test result"

        self.logging.info(
            '*** Test Complete: Covid antigen pooled simulated system test - RESULT CHECK out of range.')
