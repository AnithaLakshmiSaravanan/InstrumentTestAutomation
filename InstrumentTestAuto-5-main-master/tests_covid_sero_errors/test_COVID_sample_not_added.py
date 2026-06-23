'''
Adapted from test_DDIMER_sample_not_added.py on the 27th April 2020

This test verifies that the instrument displays an error
when sample is not added within 240 seconds in a Covid - serology
workflow.

This test verifies requirement V5P2-SSYSREQ-17811

Ref: S-RD-DOUT-00230 SARS-CoV-2 Ab Assay Proc Spec

@author: LM
'''

from __future__ import absolute_import
from framework.immuno.base_test_covid_sero import BaseTestCovidSero
from framework.assay_general.constants import SAMPLE_ADDED_TIMEOUT


class TestCovidSampleNotAdded(BaseTestCovidSero):

    def test_Covid_Sero_fluid_not_seen_in_channel(self):
        '''Covid serology simulated system test, sample not added.

            This test steps through the serology process to the point of
            adding a sample. The sample is not added and results
            in an error dialog on screen.
            ERROR 038 is triggered.

            The Test requires an instrumented device and strip.

            The strip detect sample detect and fluid detect points are controlled
            via the Pi breakout, the Strip used has a scanned image of the strip
            for edge detect and a barcode for the read.

            The UI is driven via the console touch command.

            This test could be read as::
                Given the UUT is ready to measure serology
                The user fails to add a sample within 240 seconds
                Then the Covid test should timeout

        '''

        self.logging.info(
            '*** Test Start: Covid serology simulated smoke test - sample not added.')

        self.covid_sero_setup_with_patient_user_setup()

        self.self_check_before_immuno()

        time_difference = self.get_response_time_for_sample_not_added()

        self.logging.info('Timeout is: {}'.format(time_difference))

        is_on_timeout = False

        if SAMPLE_ADDED_TIMEOUT - 1 <= float(time_difference) < SAMPLE_ADDED_TIMEOUT + 1:
            is_on_timeout = True

        self.clear_error_no_sample()

        self.complete_to_end(wait_for_test_screen=False, finish_from_test_result=False, open_the_door=False)

        assert is_on_timeout, 'ERROR: Modal Error 016 not triggered or timeout incorrect.'

        self.logging.info('*** Test Complete: Covid serology simulated smoke test - sample not added.')
