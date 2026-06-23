''''

Test to check assay run time for SARS-CoV-2 Ag assay.

'''
from __future__ import absolute_import
import time

from framework.assay_general.constants import LOT_FILE
from framework.immuno.base_test_covid_antigen import BaseTestCovidAnti



class TestCovidAntiRunTimex10(BaseTestCovidAnti):

    def get_COVID_anti_run_times(self, log_in, scan_lot_file):
        is_within_timeout_tolerance, time_stamps = self.covid_antigen_setup_no_patient_details(log_in=log_in,
                                                                                               scan_lot_file=scan_lot_file,
                                                                                               sample='Nasal')

        time_before_strip_prep = time_stamps[0]
        time_before_add_sample = time_stamps[1]

        verdict = self.run_covid_antigen_sequence()

        assert verdict, 'COVID failed to generate result - Check if QOS is negative.'

        time_end_of_test = self.complete_to_end()

        run_times = self.return_assay_run_times(time_before_strip_prep,
                                                time_before_add_sample,
                                                time_end_of_test)

        time_taken_for_patient_test_after_sample_addition = run_times.get('time_taken_for_patient_test_after_sample_addition')


        # get the parameter for TPROGRESS command from lot cal file
        tprogress_param = self.get_tprogress_param_from_lot_file(LOT_FILE)

        error_message = ("time taken for the test after sample addition {} seconds is greater than the time "
                         "specified in the script for TPROGREESS command {} seconds"
                         .format(time_taken_for_patient_test_after_sample_addition, tprogress_param))

        assert time_taken_for_patient_test_after_sample_addition < tprogress_param, error_message

        return run_times

    def test_COVID_anti_run_time_x10(self):
        '''
                Covid antigen simulated system test using a CE lot file.

                This test steps through the antigen process to the point of
                getting a result on screen.

                The Test requires an instrumented device and strip.

                The strip detect sample detect and fluid detect points are controlled
                via the Pi breakout, the Strip used has a scanned image of the strip
                for edge detect and a barcode for the read.

                The UI is driven via the console touch command.

                This test could be read as::

                    Given the UUT is ready to measure Covid antigen
                    When a nasal sample is applied
                    When the door is closed
                    When the fluid detects are triggered
                    When a suitable illumination profile is given
                    Then an appropriate COVID result is displayed

                .. note:: This test does not validate the actual result it merely
                          registers that a result was returned.
                '''

        self.logging.info('*** Test Start: Covid antigen simulated system test - Assay run time for 10 cycles.')

        run_times = []

        log_in = True
        scan_lot_file = True

        for i in range(10):
            self.logging.info("Test run {} out of 10 started".format(i + 1))

            run_times.append(self.get_COVID_anti_run_times(log_in=log_in, scan_lot_file=scan_lot_file))

            self.logging.info("Test run {} out of 10 completed".format(i + 1))

            log_in = False
            scan_lot_file = False

        self.write_assay_run_times_to_csv(data_to_write=run_times,
                                          file_name="run_times_COVID_Ag")

        self.logging.info(
            '*** Test Complete: Covid antigen simulated system test - Assay run time for 10 cycles.')
