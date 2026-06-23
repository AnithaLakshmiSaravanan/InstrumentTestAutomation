'''
Created on 27 March 2019

@author: TP

'''
from __future__ import absolute_import
from framework.inr.base_test_inr import BaseTestInr
from framework.assay_general.TR_List import TestResultList
from framework.assay_general.TR_File import TestResultFile

from framework.inr.inr_constants import FMOV_BLADDER_ONE_TARGET_THREE
from framework.page_objects.errors import ok_button_error038


class TestInrFD3(BaseTestInr):

    
    def inr_setup_with_patient_details_no_fluid_move_sample_to_FD3(self,
                                                                   log_in=True,
                                                                   home_screen=True,
                                                                   scan_lot_file=True,
                                                                   patient_id=None,
                                                                   first_name=None,
                                                                   last_name=None,
                                                                   use_plasma=False):
        
        # Step 1a.
        self.inr_setup_with_patient_user_setup(log_in, home_screen, scan_lot_file,
                                               patient_id, first_name, last_name,
                                               use_plasma)

        self.self_check_before_inr()
        
        self._add_sample()
        
        self._close_the_door()
        
        # STep 1b.
        time_difference = self.get_response_time_for_fluid_error_message_038(FMOV_BLADDER_ONE_TARGET_THREE)
        
        # Step 1c.
        self.logging.info('Timeout is: {}'.format(time_difference))
        
        is_on_timeout = False
        
        if (6.0 <= float(time_difference) < 7.0):
            is_on_timeout = True
            
        return is_on_timeout
    
    
    @staticmethod
    def _is_last_test_invalid():
        """ A test result file is interpreted as invalid if testErrorCode is non-zero.

            :return: true if last test result is invalid
        """

        tr_list = TestResultList().get_list_of_results()
        tr_list.sort(reverse=True)
        test_result_set = tr_list[0]

        tr_file = TestResultFile(test_result_set)

        return tr_file.tst_error_code != 0


    def test_INR_fluid_not_detected_FD3(self):
        '''INR Simulated Smoke Test, fluid not detected at electrode FD3
            
            This test runs through the INR assay till use error 038 is triggered.
            
            The test should read as follow:
                When a sample is provided but no fluid reaches electrode FD3 after the correct bladder move,
                Then a dialogue showing error 038 is displayed and
                the test is aborted after 6s of sending the command FMOV
                Then the test is aborted 

        '''

        self.logging.info(
            '*** Test Start: INR Simulated Smoke Test, Low INR Range, fluid not detected at electrode FD3')
        
        verdict = self.inr_setup_with_patient_details_no_fluid_move_sample_to_FD3()
        
        assert verdict, 'ERROR: Error not detected or timeout is incorrect'
        
        # Steps 2 - 4
        self.clear_error_and_complete_to_end(specific_error_button=ok_button_error038)
        
        # Step 5
        assert self._is_last_test_invalid(), "Expected invalid test result"

        self.logging.info(
            '*** Test Completed: INR Simulated Smoke Test, Low INR Range, fluid not detected at electrode FD3')
