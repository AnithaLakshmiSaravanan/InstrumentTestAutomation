''''

Test to check assay run time for INR assay - Using Nasal Swab sample type.

'''

from __future__ import absolute_import
from framework.assay_general.constants import PLASMA_FILTER, LOT_FILE
from framework.inr.base_test_inr import BaseTestInr
from framework.inr.inr_constants import (DIGIPOT_VALUES, LOWER_INR_TIMES)

EXPECTED_ASSAY_RUN_TIME_SECS = 170

class TestInrAssayRunTime(BaseTestInr):

    def test_INR_assay_run_time(self):
        '''
        This test steps through the INR process to the point of
        getting a result on screen.

        The Test requires an instrumented device and strip.

        The strip detect sample detect and fluid detect points are controlled
        via the Pi breakout, the Strip used has a scanned image of the strip
        for edge detect and a barcode for the read.

        The UI is driven via the console touch command.

        This test could be read as::

            Given the UUT is ready to measure INR
            When a sample is applied
            When the door is closed
            When the fluid detects are triggered
            When a suitable illumination profile is given
            Then an appropriate INR result is displayed

        .. note:: This test does not validate the actual result it merely
                  registers that a result was returned.


        '''

        self.logging.info(
            '*** Test Start: INR simulated system test - Assay run time.')

        time_stamps = self.inr_setup_no_patient_plasma()

        time_before_strip_prep = time_stamps[0]
        time_before_add_sample = time_stamps[1]

        verdict = self.run_inr_sequence_with_ohct(
            DIGIPOT_VALUES, LOWER_INR_TIMES, PLASMA_FILTER)

        time_end_of_test = self.complete_to_end()

        assert verdict, 'FAIL: INR failed to generate result'


        run_times = self.return_assay_run_times(time_before_strip_prep,
                                                time_before_add_sample,
                                                time_end_of_test)

        time_taken_for_patient_test_after_sample_addition = run_times[
            "time_taken_for_patient_test_after_sample_addition"]

        assert time_taken_for_patient_test_after_sample_addition <= EXPECTED_ASSAY_RUN_TIME_SECS, (
            f"Time taken for the test after sample addition {time_taken_for_patient_test_after_sample_addition} "
            f"seconds is greater than the time specified in the requirement: {EXPECTED_ASSAY_RUN_TIME_SECS} seconds"
        )

        self.logging.info(
            '*** Test Complete: INR simulated system test - Assay run time.')
