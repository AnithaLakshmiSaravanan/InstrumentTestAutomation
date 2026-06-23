'''

Adapted from test_DDIMER_abort_test_on_no_door_close on the 27th April 2020

Here we assess that the instrument correctly handles
the situation when door is not closed within 13 seconds
after the Door Close screen has been displayed.

This test verifies requirement V5P2-SSYSREQ-17813

Ref: S-RD-DOUT-00230 SARS-CoV-2 Ab Assay Proc Spec

@author: LM
'''

from __future__ import absolute_import
from framework.immuno.base_test_covid_sero import BaseTestCovidSero


class TestCovidAbortOnDoorClose(BaseTestCovidSero):

    def test_Covid_Sero_skipping_door_close(self):
        '''Covid serology simulated smoke tests, door not closed within 13 seconds.

            This test steps through the serology process to the point of
            the instrument waiting for door to close.

            The Test requires an instrumented device and strip.

            The strip detect sample detect and fluid detect points are controlled
            via the Pi breakout, the Strip used has a scanned image of the strip
            for edge detect and a barcode for the read.

            The UI is driven via the console touch command.

            This test could be read as::
                Given the UUT is ready to measure serology
                Given that the door is not closed within 13 seconds
                of the door close screen being displayed
                The instrument throws an error and times out.

        '''

        self.logging.info(
            '*** Test Start: Covid serology simulated smoke test - door not closed.')

        verdict = self.covid_sero_setup_with_patient_details(skip_door_close=True)

        self._close_the_door()

        self.clear_error_and_complete_to_end()

        assert verdict, 'ERROR: Error not detected or timeout is incorrect'

        assert self.is_last_test_invalid(), "Expected invalid test result"

        self.logging.info('*** Test Complete: Covid serology simulated smoke test - door not closed.')

