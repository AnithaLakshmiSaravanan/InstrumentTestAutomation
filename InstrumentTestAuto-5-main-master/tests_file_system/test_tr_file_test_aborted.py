'''
Created on 8th March 2018

@author: lm
'''

from __future__ import absolute_import
from framework.inr.base_test_inr_with_persistent_data import BaseTestInr_with_persistent_data
from framework.assay_general.constants import (ANIM_MED_WAIT, TEST_SAVE_AND_UPLOAD)


class TestTRFileTestAborted(BaseTestInr_with_persistent_data):
    

    def test_save_test_result_modal_error(self):
        '''INR Simulated Smoke Test, Low INR Range
        
        This test steps through the INR process until just after the point
        the sample has been added. Have reached this point, the test is
        cancelled by pressing the cancel button, and then confirming the
        action.
        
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
        self.log_start('test_INR_low_smoke')
        self.logging.info(
            '*** Test Start: INR Simulated Smoke Test, Low INR Range')
        
        self.inr_setup_no_patient()
        
        self.sleep(ANIM_MED_WAIT)
        self._cancel_running_test(TEST_SAVE_AND_UPLOAD)
        
        self.complete_to_end()
        
        trList = self.get_list_of_results()
        
        assert len(trList) > 0, 'No test result file saved on the filesystem after test was aborted'
