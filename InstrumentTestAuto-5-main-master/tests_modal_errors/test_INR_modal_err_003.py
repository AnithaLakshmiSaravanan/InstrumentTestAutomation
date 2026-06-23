'''
Created on 31TH mAY 2018

@author: LM
'''

from __future__ import absolute_import

from framework.config.ui_strings import UI_STRINGS
from framework.inr.base_test_inr import BaseTestInr
from framework.assay_general.TR_List import TestResultList
from framework.assay_general.TR_File import TestResultFile

from framework.assay_general.constants import (ANIM_MED_WAIT, ANIM_MIN_WAIT, ERROR_CODE_STRIP_REMOVED)


class TestInrModalErr003(BaseTestInr):

    
    def _trigger_modal_error_003(self):
        return self.wait_for_serial_output(UI_STRINGS.MODAL_ERROR_003_GUI,
                                           test_step=False,
                                           wrapped_command=self.strip.remove_strip)
        
    
    def _clear_modal_error_003_and_complete_to_end(self):
        self.sleep(ANIM_MIN_WAIT)
        self.touch_ui_object(self.po.errors.ok_button_error003)
        self.sleep(ANIM_MIN_WAIT)
        self.complete_to_end(open_the_door=False, remove_strip=False)
    
    
    @staticmethod
    def _verify_test_error_code():
        """ A test result file is interpreted as invalid if testErrorCode is non-zero.
            :return: true if last test result is invalid
        """

        tr_list = TestResultList().get_list_of_results()
        tr_list.sort(reverse=True)
        test_result_set = tr_list[0]

        tr_file = TestResultFile(test_result_set)

        return tr_file.tst_error_code == int(ERROR_CODE_STRIP_REMOVED)
    
        
    def inr_setup_with_patient_details_no_fluid_move_TC_204(self,
                                                     log_in=True,
                                                     home_screen=True,
                                                     scan_lot_file=True,
                                                     patient_id=None,
                                                     first_name=None,
                                                     last_name=None,
                                                     use_plasma=False):
        
        self.inr_setup_with_patient_user_setup(log_in, home_screen, scan_lot_file,
                                               patient_id, first_name, last_name,
                                               use_plasma)
        
        self.self_check_before_inr()
        
        self._add_sample()
        
        
    def test_INR_low_smoke_modal_err_003(self):
        '''INR Simulated Smoke Test, Low INR Range, modal error 003 (strip removed before requested)

        This test steps through the INR process till a modal error is generated.

        The error here is triggered by opening the UUT door before authorised

        The Test requires an instrumented device and strip.

        The strip detect sample detect and fluid detect points are controlled
        via the Pi breakout, the Strip used has a scanned image of the strip
        for edge detect and a barcode for the read.

        The UI is driven via the console touch command.

        This test could be read as::

            Given the UUT is running an INR assay 
            When the strip is removed before prompted to do so
            Then a modal error pop up is displayed and the test is aborted

        '''
        self.log_start('test_modal_error_003')
        self.logging.info(
            '*** Test Start: INR Simulated Smoke Test, Modal Error 00')
        
        # Steps 1 - 7 in TC-204
        self.inr_setup_with_patient_details_no_fluid_move_TC_204()
        
        # Step 8 in TC-204
        assert self._trigger_modal_error_003(), 'ERROR: Modal error 003 not found'
        
        # Step 9 - 10 in TC-204
        self._clear_modal_error_003_and_complete_to_end()
        
        self.sleep(ANIM_MED_WAIT)
        
        # Step 11 in TC-204 - No result was cretead and error code is 3506
        test_error_code = self._verify_test_error_code() 
        
        assert test_error_code, 'ERROR: Incorrect error code in Test Results'

        self.logging.info(
            '*** Test Complete: INR Simulated Smoke Test, Modal Error 003')
