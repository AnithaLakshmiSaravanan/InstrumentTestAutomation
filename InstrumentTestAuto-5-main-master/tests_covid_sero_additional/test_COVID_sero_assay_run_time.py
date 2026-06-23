'''

Test to check assay run time for SARS-CoV-2 Ab assay.

'''
from __future__ import absolute_import
from framework.assay_general.constants import WHOLE_BLOOD_FILTER
from framework.immuno.base_test_covid_sero import BaseTestCovidSero

EXPECTED_ASSAY_RUN_TIME_SECS = 720


class TestCovidSeroAssayRunTime(BaseTestCovidSero):

    def test_Covid_sero_run_time(self):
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

        self.logging.info('*** Test Start: Covid Sero simulated system test - Assay run time with CE lot file.')

        is_within_timeout_tolerance, time_stamps = self.covid_sero_setup_no_patient_details(sample='Capillary',
                                                                                            ohct_filter=WHOLE_BLOOD_FILTER)

        time_before_strip_prep = time_stamps[0]
        time_before_add_sample = time_stamps[1]

        verdict = self.run_covid_sequence()

        time_end_of_test = self.complete_to_end()

        assert verdict, 'FAIL: Covid Serology failed to generate result - Check if QOS is negative.'

        run_times = self.return_assay_run_times(time_before_strip_prep,
                                                time_before_add_sample,
                                                time_end_of_test)

        time_taken_for_patient_test_after_sample_addition = run_times[
            "time_taken_for_patient_test_after_sample_addition"]

        error_message = ("time taken for the test after sample addition {} seconds is greater than the time "
                         "specified in the requirement: {} seconds"
                         .format(time_taken_for_patient_test_after_sample_addition, EXPECTED_ASSAY_RUN_TIME_SECS))

        assert time_taken_for_patient_test_after_sample_addition <= EXPECTED_ASSAY_RUN_TIME_SECS, error_message

        self.write_assay_run_times_to_csv(data_to_write=run_times, file_name="run_times_COVID_sero")

        self.logging.info(
            '*** Test Complete: Covid Sero simulated system test - Assay run time with CE lot file.')
