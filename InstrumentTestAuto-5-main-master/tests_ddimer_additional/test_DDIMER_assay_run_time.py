"""
Test for D-Dimer assay run time validation.

This test verifies that the D-Dimer assay run time for a capillary blood sample
is less than or equal to 5 minutes.
"""

from __future__ import absolute_import
from framework.assay_general.constants import WHOLE_BLOOD_FILTER, LOT_FILE
from framework.immuno.base_test_ddimer import BaseTestDDimer

EXPECTED_ASSAY_RUN_TIME_SECS = 300

class TestDdimerAssayRunTime(BaseTestDDimer):


    def test_DDIMER_aasay_run_time(self):
        """
        Validates the D-Dimer assay run time after sample addition.

        This test progresses through the D-Dimer assay sequence and verifies that
        the total run time after sample addition does not exceed 5 minutes (300 seconds).

        Raises:
            AssertionError: If the D-Dimer result is not generated, or if the
                            calculated run time exceeds the specified requirement.
        """

        self.logging.info('*** Test Start: DDIMER simulated system test - Assay run time')

        is_within_timeout_tolerance, time_stamps = self.ddimer_setup_no_patient_details(sample='Capillary',
                                                                                        ohct_filter=WHOLE_BLOOD_FILTER)

        time_before_strip_prep = time_stamps[0]
        time_before_add_sample = time_stamps[1]

        verdict = self.run_ddimer_sequence()

        time_end_of_test = self.complete_to_end()

        assert verdict, 'FAIL: DDIMER failed to generate result - Check if QOS is negative.'

        run_times = self.return_assay_run_times(time_before_strip_prep,
                                                 time_before_add_sample,
                                                 time_end_of_test)

        time_taken_for_patient_test_after_sample_addition = run_times["time_taken_for_patient_test_after_sample_addition"]

        assert time_taken_for_patient_test_after_sample_addition <= EXPECTED_ASSAY_RUN_TIME_SECS, (
            f"Time taken for the test after sample addition {time_taken_for_patient_test_after_sample_addition} "
            f"seconds is greater than the time specified in the requirement: {EXPECTED_ASSAY_RUN_TIME_SECS} seconds"
        )

        self.logging.info('*** Test Complete: DDIMER simulated system test  - Assay run time.')


