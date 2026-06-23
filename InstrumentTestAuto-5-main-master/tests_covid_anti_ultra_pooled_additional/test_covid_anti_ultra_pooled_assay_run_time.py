"""

Test for Covid Antigen Ultra Pooled Assay - Measuring assay run time using a Nasal Swab sample type.

This test verifies that the assay run time for the Covid Antigen Ultra Pooled assay is within the expected limits
when using a nasal swab sample.

The expected total run time is 480 seconds,
while the time taken after sample addition should not exceed 300 seconds.

"""
from __future__ import absolute_import
from framework.immuno.base_test_covid_antigen_ultra_pooled import BaseTestCovidAntiUltraPooled

EXPECTED_ASSAY_RUN_TIME_SECS_TOTAL = 480  # TS-SSYSREQ-179

EXPECTED_ASSAY_RUN_TIME_SECS_AFTER_ADDING_SAMPLE = 300  # TS-SSYSREQ-178


class TestCovidAntiUltraPooledRunTime(BaseTestCovidAntiUltraPooled):

    def test_Covid_Anti_Ultra_pooled_run_time(self):
        """
        Simulated system test for the Covid Antigen Ultra Pooled assay - Measuring assay run time.

        This test steps through the antigen testing process and verifies that the run time
        does not exceed the expected value.
        The process includes:
        1. Preparing the instrument with a nasal sample.
        2. Running the antigen test sequence.
        3. Record the total assay run time and compare it against the maximum allowed value (480 seconds).
        4. Record the time taken after sample addition and compare it against the limit (300 seconds).

        This test does not validate the assay result but checks if the assay completes within the expected run time.
        """

        self.logging.info('*** Test Start: Covid Antigen Ultra pooled simulated system test - Assay run time.')

        is_within_timeout_tolerance, time_stamps = self.covid_antigen_ultra_pooled_setup_with_patient_details_run_time()

        time_before_strip_prep = time_stamps[0]
        time_before_add_sample = time_stamps[1]

        verdict = self.run_covid_antigen_ultra_pooled_sequence()

        time_end_of_test = self.complete_to_end()

        assert verdict, 'FAIL: Covid Antigen Ultra pooled failed to generate result - Check if QOS is negative.'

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

        self.logging.info('*** Test Complete: Covid Antigen Ultra Pooled simulated system test'
                          ' - Assay run time.')
