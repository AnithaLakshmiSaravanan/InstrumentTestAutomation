''''

Test to check assay run time for INR assay.

'''
from __future__ import absolute_import
import time

from framework.assay_general.constants import PLASMA_FILTER, LOT_FILE
from framework.inr.base_test_inr import BaseTestInr
from framework.inr.inr_constants import (DIGIPOT_VALUES, LOWER_INR_TIMES)



class TestInrRunTimex10(BaseTestInr):

    def get_INR_run_times(self, log_in, scan_lot_file):
        time_stamps = self.inr_setup_no_patient_plasma(log_in=log_in,
                                                       scan_lot_file=scan_lot_file)

        time_before_strip_prep = time_stamps[0]
        time_before_add_sample = time_stamps[1]

        verdict = self.run_inr_sequence_with_ohct(
            DIGIPOT_VALUES, LOWER_INR_TIMES, PLASMA_FILTER)

        time_end_of_test = self.complete_to_end()

        assert verdict, 'INR failed to generate result'

        run_times = self.return_assay_run_times(time_before_strip_prep,
                                                time_before_add_sample,
                                                time_end_of_test)

        time_taken_for_patient_test_after_sample_addition = run_times.get(
            'time_taken_for_patient_test_after_sample_addition')

        # get the parameter for TPROGRESS command from lot cal file
        tprogress_param = self.get_tprogress_param_from_lot_file(LOT_FILE)

        error_message = ("time taken for the test after sample addition {} seconds is greater than the time "
                         "specified in the script for TPROGREESS command {} seconds"
                         .format(time_taken_for_patient_test_after_sample_addition, tprogress_param))

        assert time_taken_for_patient_test_after_sample_addition < tprogress_param, error_message

        return run_times

    def test_INR_run_time_x10(self):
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
            '*** Test Start: INR simulated system test - Assay run time for ten cycles.')

        run_times = []

        log_in = True
        scan_lot_file = True

        for i in range(10):
            self.logging.info("Test run {} out of 10 started".format(i + 1))

            run_times.append(self.get_INR_run_times(log_in=log_in, scan_lot_file=scan_lot_file))

            self.logging.info("Test run {} out of 10 completed".format(i + 1))

            log_in = False
            scan_lot_file = False

        self.write_assay_run_times_to_csv(data_to_write=run_times,
                                          file_name="run_times_INR")

        self.logging.info(
            '*** Test Complete: INR simulated system test - Assay run time for ten cycles.')
