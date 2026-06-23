'''
Created on 7th Dec 2018

@author: nho
'''

from __future__ import absolute_import
from framework.inr.base_test_inr import BaseTestInr
from framework.assay_general.constants import TEST_SAVE_AND_UPLOAD, ANIM_MIN_WAIT


class TestInrCancelledWhileInProgress(BaseTestInr):

    def test_INR_fluid_not_seen_in_channel(self):
        '''INR Simulated Smoke Test, INR Cancelled While In Progress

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
                The user cancels the test after applying the sample
                The INR test result (failure) is displayed
                The rig can tear down back to the Home Screen 

        '''
        
        self.logging.info(
            '*** Test Start: INR Simulated Smoke Test, INR Cancelled While In Progress')
        
        self.inr_setup_no_patient()
        
        self.sleep(ANIM_MIN_WAIT)
        self._cancel_running_test(TEST_SAVE_AND_UPLOAD)
        
        self.complete_to_end()
        
        self.logging.info('*** Test Complete: INR Cancelled While In Progress')
