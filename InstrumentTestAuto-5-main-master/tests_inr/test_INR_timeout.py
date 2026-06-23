'''
Created on 23 Jan 2018

@author: lm
'''

from __future__ import absolute_import

from framework.config.ui_strings import UI_STRINGS
from framework.inr.base_test_inr import BaseTestInr, MINIMAL_PAUSE
from framework.inr.inr_constants import REALTIME_CT_NOT_FOUND
from framework.assay_general.constants import TEST_SAVE_AND_UPLOAD


class TestInrTimeout(BaseTestInr):

    def test_INR_Timeout(self):
        '''INR Simulated Smoke Test, INR timeout test

            This test steps through the INR process to the point of
            getting a timeout result on screen.

            The Test requires an instrumented device and strip.

            The strip detect sample detect and fluid detect points are controlled
            via the Pi breakout, the Strip used has a scanned image of the strip
            for edge detect and a barcode for the read.

            The UI is driven via the console touch command.

            This test could be read as::

                Given the UUT is ready to measure INR 
                When to light excitation is provided
                Then the INR test should timeout

        '''

        self.logging.info(
            '*** Test Start: INR Simulated Smoke Test, INR timeout Test')

        self.inr_setup_no_patient()

        assert self.wait_for_serial_output(REALTIME_CT_NOT_FOUND,
                                           timeout=200,
                                           test_step=False
                                           ), 'An INR result was created during the time out test!'
        
        output = self.wait_for_serial_output(TEST_SAVE_AND_UPLOAD,
                                    timeout=200, test_step=True)
        
        if UI_STRINGS.MODAL_ERROR_019_GUI in output:
            # if the modal error has already displayed, just clear it
            self.sleep(MINIMAL_PAUSE)
            self.po.errors.ok_button_error019.touch()
        else:
            self.catch_and_clear_hematocrit_out_of_range_error()
        
        self.complete_to_end()

        self.logging.info(
            '*** Test Complete: INR Simulated Smoke Test, TestInrTimeout')
