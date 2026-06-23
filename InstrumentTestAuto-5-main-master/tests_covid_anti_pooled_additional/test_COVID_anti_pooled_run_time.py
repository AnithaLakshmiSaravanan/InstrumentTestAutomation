"""
Test to verify the assay run time for the Covid Antigen Assay using a Nasal Swab sample type.

The test checks if the total time taken from sample addition to result generation meets the expected
assay runtime.
The CE lot calibration file is used in this process, and it ensures that the assay
completes within the acceptable run time defined in the requirements.
"""

from __future__ import absolute_import
from framework.immuno.base_test_covid_antigen_pooled import BaseTestCovidAntiPooled

EXPECTED_ASSAY_RUN_TIME_SECS_AFTER_ADDING_SAMPLE = 720  # TS-SSYSREQ-82

EXPECTED_ASSAY_RUN_TIME_SECS_TOTAL = 900  # TS-SSYSREQ-83


class TestCovidAntiPooledNasalRunTime(BaseTestCovidAntiPooled):

    def test_Covid_Anti_Pooled_nasal_run_time(self):
        """
        Simulated system test for measuring the run time of the Covid Pooled Antigen Assay.

        This test steps through the antigen assay process using a nasal swab sample and checks
        whether the total run time and the time after sample addition are within the specified limits.

        Test flow:
            1. Prepare the instrument using a nasal sample.
            2. Execute the antigen test sequence.
            3. Record the total assay run time and compare it with the maximum allowable value (900 seconds).
            4. Record the time taken after sample addition and compare it with the specified limit (720 seconds).

        This test does not validate the result of the assay
        but verifies that the process completes within the expected run time.
        """

        self.logging.info(
            '*** Test Start: Covid Antigen Pooled simulated system test - Assay run time with CE lot file.')

        is_within_timeout_tolerance, time_stamps = self.covid_pooled_antigen_setup_with_patient_details(
            num_of_patients_to_add=2)

        time_before_strip_prep = time_stamps[0]
        time_before_add_sample = time_stamps[1]

        verdict = self.run_covid_antigen_sequence()

        time_end_of_test = self.complete_to_end()

        assert verdict, 'FAIL: Covid Antigen failed to generate result - Check if QOS is negative.'

        run_times = self.return_assay_run_times(time_before_strip_prep,
                                                time_before_add_sample,
                                                time_end_of_test)

        total_time = run_times["total_time"]

        error_message = ("total time {} seconds is greater than the time "
                         "specified in the requirement: {} seconds"
                         .format(total_time, EXPECTED_ASSAY_RUN_TIME_SECS_TOTAL))

        assert total_time <= EXPECTED_ASSAY_RUN_TIME_SECS_TOTAL, error_message

        time_taken_for_patient_test_after_sample_addition = run_times[
            "time_taken_for_patient_test_after_sample_addition"]

        error_message = ("time_taken_for_patient_test_after_sample_addition: {} seconds is greater than the time "
                         "specified in the requirement: {} seconds"
                         .format(time_taken_for_patient_test_after_sample_addition,
                                 EXPECTED_ASSAY_RUN_TIME_SECS_AFTER_ADDING_SAMPLE))

        assert time_taken_for_patient_test_after_sample_addition <= EXPECTED_ASSAY_RUN_TIME_SECS_AFTER_ADDING_SAMPLE, (
            error_message)

        self.logging.info(
            '*** Test Complete: Covid Antigen Pooled simulated system test - Assay run time with CE lot file.')
