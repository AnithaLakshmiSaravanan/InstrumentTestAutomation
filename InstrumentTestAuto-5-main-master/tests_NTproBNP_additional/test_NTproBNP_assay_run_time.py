"""
NT-proBNP Assay Test - Run Time Validation

This script defines a test for the NT-proBNP assay using a capillary blood sample.
The test verifies that the assay run time meets the requirement defined in TS-SSYSREQ-209:
"The NT-proBNP assay time should be less than or equal to 12 minutes to complete."
"""

from __future__ import absolute_import
from framework.assay_general.constants import WHOLE_BLOOD_FILTER
from framework.immuno.base_test_NTproBNP import BaseTestNTproBNP

EXPECTED_ASSAY_RUN_TIME_SECS = 720  # TS-SSYSREQ-209


class TestNTproBNPRunTime(BaseTestNTproBNP):

    def test_NTproBNP_Capillary(self):
        """
        Simulated system test for NT-proBNP assay run time validation

        This test progresses through the NT-proBNP assay sequence and validates that the assay run time after sample
        addition meets the requirement of being <= 12 minutes

        Test Flow:
         1. Set up the assay with a capillary sample and necessary filters.
         2. Record time stamps at critical assay steps (before strip preparation, before sample addition and
            end of test).
         3. Calculate the run time after sample addition.
         4. Verify that the calculated run time is within the specified requirement (<=720 seconds)

         Assertions:
            - The system successfully generates a result.
            - The calculated run time meets the requirement.


        Raises:
            AssertionError: If the result is not generated or the run time exceeds the requirement.

        Note:
            THis test does not validate the assay's clinical accuracy,
            it focuses on solely on run time verification.


        """

        self.logging.info('*** Test Start: NT-proBNP simulated system test - Assay run time')

        is_within_timeout_tolerance, time_stamps = self.NTproBNP_setup_with_patient_details(
            sample='Capillary', ohct_filter=WHOLE_BLOOD_FILTER)

        time_before_strip_prep = time_stamps[0]
        time_before_add_sample = time_stamps[1]

        verdict = self.run_NTproBNP_sequence()

        time_end_of_test = self.complete_to_end()

        assert verdict, 'NT-proBNP failed to generate result - Check if QOS is negative.'

        run_times = self.return_assay_run_times(time_before_strip_prep,
                                                time_before_add_sample,
                                                time_end_of_test)

        time_taken_for_patient_test_after_sample_addition = run_times[
            "time_taken_for_patient_test_after_sample_addition"]

        error_message = ("time taken for the test after sample addition {} seconds is greater than the time "
                         "specified in the requirement: {} seconds"
                         .format(time_taken_for_patient_test_after_sample_addition, EXPECTED_ASSAY_RUN_TIME_SECS))

        assert time_taken_for_patient_test_after_sample_addition <= EXPECTED_ASSAY_RUN_TIME_SECS, error_message

        self.write_assay_run_times_to_csv(data_to_write=run_times, file_name="run_times_NTproBNP")

        self.logging.info('*** Test Complete: NT-proBNP simulated system test - Assay run time test.')
