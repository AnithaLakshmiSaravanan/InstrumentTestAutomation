'''
Created on 25TH March 2019

Test that verifies TC-299
INRP 057
Ref: S-RD-DOUT-00080 INR Assay Proc Spec R3

@author: AD
'''

from __future__ import absolute_import

from framework.config.ui_strings import UI_STRINGS
from framework.inr.base_test_inr import BaseTestInr
from framework.assay_general.TR_List import TestResultList
from framework.assay_general.TR_File import TestResultFile

from framework.assay_general.constants import (ANIM_MIN_WAIT, ERROR_CODE_DCLOSE_TIMEOUT)
from framework.page_objects.errors.error016_test_timeout import ok_button_error016


class TestDoorCloseTimeout(BaseTestInr):
    '''
    POC-4547
    Helix TC-299-This test assesses that the instrument correctly 
    handles the situation when the door is not closed before timeout.
    -Test timeout dialogue is displayed on the screen with GUI error 016
    -testErrorCode = 3600 appears in  the test result file
    '''
    
        
    def _trigger_modal_error_016(self):
        # Step 18.
        return self.wait_for_serial_output(UI_STRINGS.MODAL_ERROR_016_GUI,
                                           timeout=16,
                                           test_step = True)
        
    
    def _clear_modal_error_016_and_complete_to_end(self):
        self.sleep(ANIM_MIN_WAIT)
        # Step 19.
        self.touch_ui_object(ok_button_error016)
        self.sleep(ANIM_MIN_WAIT)
        self.complete_to_end(open_the_door=False)
    
    
    @staticmethod
    def _verify_test_error_code():
        """ A test result file is interpreted as invalid if testErrorCode is non-zero.
            :return: true if last test result is invalid
        """

        tr_list = TestResultList().get_list_of_results()
        tr_list.sort(reverse=True)
        test_result_set = tr_list[0]

        tr_file = TestResultFile(test_result_set)

        return tr_file.tst_error_code == int(ERROR_CODE_DCLOSE_TIMEOUT)
    

    def inr_setup_no_patient_modal_error_016(self):
        # Steps 4 - 14.
        self.inr_setup_with_patient_user_setup(log_in=True, home_screen=True, scan_lot_file=True,
                                           patient_id=None, first_name=None, last_name=None,
                                           use_plasma=False)
        # Steps 15 - 16.
        self.self_check_before_inr()
        
        # Step 17.
        self._add_sample()
    
   
    def test_door_close_timeout(self):
        '''INR Simulated System Test

        This test steps through the INR process till a modal error is generated.

        The error here is triggered by not closing the door before the timeout.

        The Test requires an instrumented device and strip.

        The strip detect sample detect and fluid detect points are controlled
        via the Pi breakout, the Strip used has a scanned image of the strip
        for edge detect and a barcode for the read.

        The UI is driven via the console touch command.

        This test could be read as::

            Given the UUT is running an INR assay 
            Given the sample has been added
            When the door is not closed before timeout
            Then a modal error 016 pop up is displayed
            and the test is aborted.

        '''

        self.logging.info(
            '*** Test Start: Door Close timeout, Modal Error 016')
        
        # Steps 4 - 17
        self.inr_setup_no_patient_modal_error_016()
        
        # Step 18.
        assert self._trigger_modal_error_016(), "ERROR: NO TEST TIMEOUT EVENT"
        
        # Steps 19 - 22.
        self._clear_modal_error_016_and_complete_to_end()
        
        # Steps 23 - 27.
        test_error_code = self._verify_test_error_code() 
        
        assert test_error_code, 'ERROR: Incorrect error code in Test Results' 
