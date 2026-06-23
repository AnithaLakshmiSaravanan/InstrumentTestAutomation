'''
Created on 23 Jan 2018

@author: lm
'''

from __future__ import absolute_import

from framework.config.ui_strings import UI_STRINGS
from framework.inr.base_test_inr import BaseTestInr
from framework.assay_general.constants import FMOV_TIMEOUT
from framework.page_objects.errors import ok_button_error038


class TestInrFluidNotSeenInChannel(BaseTestInr):

    def test_INR_fluid_not_seen_in_channel(self):
        '''INR Simulated Smoke Test, INR fluid not seen in channel test

            This test steps through the INR process to the point of
            adding a sample. It then fails to move the sample, and results
            in an error dialog on screen.

            The Test requires an instrumented device and strip.

            The strip detect sample detect and fluid detect points are conterolled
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
        
        self.inr_setup_no_patient_no_fuild_move()
        
        output = self.wait_for_serial_output(FMOV_TIMEOUT,
                                             timeout=200,
                                             test_step=True)
        
        assert output, 'An INR result was created during the time out test!'
        
        self.wait_for_serial_output(UI_STRINGS.ERROR_SAMPLE_ERROR_GUI,
                                    timeout=10,
                                    test_step=True)
        
        self.sleep(3)
        self.clear_error_and_complete_to_end(specific_error_button=ok_button_error038)
        
        self.logging.info('*** Test Complete: INR Simulated Smoke Test, TestInrTimeout')
