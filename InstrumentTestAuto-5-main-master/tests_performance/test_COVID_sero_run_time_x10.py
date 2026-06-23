''''
Test to check performance of assay run time for SARS-CoV-2 Ab assay.
'''
from __future__ import absolute_import
import datetime
import time

from framework.assay_general.constants import ANIM_MIN_WAIT, ANIM_MED_WAIT, LOT_FILE, WHOLE_BLOOD_FILTER
from framework.immuno.base_test_covid_sero import BaseTestCovidSero



class TestCovidSeroRunTimex10(BaseTestCovidSero):

    def get_COVID_sero_run_times(self, log_in, scan_lot_file):
        is_within_timeout_tolerance, time_stamps = self.covid_sero_setup_no_patient_details(log_in=log_in,
                                                                                            scan_lot_file=scan_lot_file,
                                                                                            sample='Capillary',
                                                                                            ohct_filter=WHOLE_BLOOD_FILTER)

        time_before_strip_prep = time_stamps[0]
        time_before_add_sample = time_stamps[1]

        verdict = self.run_covid_sequence()

        assert verdict, 'COVID failed to generate result - Check if QOS is negative.'

        time_end_of_test = self.complete_to_end()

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

    def test_COVID_sero_run_time_x10(self):
        '''Covid serology simulated system test.

                This test steps through the serology process to the point of
                getting a result on screen.

                The Test requires an instrumented device and strip.

                The strip detect sample detect and fluid detect points are controlled
                via the Pi breakout, the Strip used has a scanned image of the strip
                for edge detect and a barcode for the read.

                The UI is driven via the console touch command.

                This test could be read as::

                    Given the UUT is ready to measure serology
                    When a capillary sample is applied
                    When the door is closed
                    When the fluid detects are triggered
                    When a suitable illumination profile is given
                    Then an appropriate COVID result is displayed

                .. note:: This test does not validate the actual result it merely
                          registers that a result was returned.


                '''

        self.logging.info('*** Test Start: Covid serology simulated system test - Assay run time for 10 cycles.')

        run_times = []

        log_in = True
        scan_lot_file = True

        for i in range(10):
            self.logging.info("Test run {} out of 10 started".format(i + 1))

            run_times.append(self.get_COVID_sero_run_times(log_in=log_in, scan_lot_file=scan_lot_file))

            self.logging.info("Test run {} out of 10 completed".format(i + 1))

            log_in = False
            scan_lot_file = False

        self.write_assay_run_times_to_csv(data_to_write=run_times,
                                          file_name="run_times_COVID_Ab")

        self.logging.info(
            '*** Test Complete: Covid serology simulated system test - Assay run time for 10 cycles.')
