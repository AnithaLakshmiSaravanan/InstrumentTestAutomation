'''
Created on 7th Dec 2018

@author: nho
'''

from __future__ import absolute_import

from framework.config.ui_strings import UI_STRINGS
from framework.inr.base_test_inr import BaseTestInr
from framework.assay_general.constants import ANIM_MIN_WAIT


class TestInrSampleNotAdded(BaseTestInr):

    def test_INR_fluid_not_seen_in_channel(self):
        '''INR Simulated Smoke Test, INR sample not added

            This test steps through the INR process to the point of
            adding a sample. The sample is not added and results
            in an error dialog on screen.

            The Test requires an instrumented device and strip.

            The strip detect sample detect and fluid detect points are controlled
            via the Pi breakout, the Strip used has a scanned image of the strip
            for edge detect and a barcode for the read.

            The UI is driven via the console touch command.

            This test could be read as::
                Given the UUT is ready to measure INR 
                The user fails to add a sample 
                Then the INR test should timeout

        '''
        
        self.logging.info(
            '*** Test Start: INR Simulated Smoke Test, INR timeout Test')
        
        self.inr_setup_with_patient_user_setup()
        
        self.self_check_before_inr()
        
        self.wait_for_serial_output(UI_STRINGS.MODAL_ERROR_016_GUI,
                                    timeout=270,
                                    test_step=True)
        
        self.sleep(ANIM_MIN_WAIT)
        self.clear_error_no_sample()

        self.sleep(ANIM_MIN_WAIT)
        self.remove_strip_and_close_door()
        self._wait_for_home_screen()
        
        self.logging.info('*** Test Complete: INR Simulated Smoke Test, TestInrTimeout')
