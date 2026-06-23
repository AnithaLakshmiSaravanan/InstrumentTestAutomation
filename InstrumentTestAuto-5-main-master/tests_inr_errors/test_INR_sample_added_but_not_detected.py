'''
Created on 3rd of February

Test to verify SRS-4526:
The software shall report an error and abort the test after
the apply sample command has been complied with, but a sample
is no longer detected on the strip.

@author: TP

'''

from __future__ import absolute_import
from framework.assay_general.TR_List import TestResultList
from framework.assay_general.TR_File import TestResultFile
from framework.config.ui_strings import UI_STRINGS
from framework.inr.base_test_inr import BaseTestInr

from framework.assay_general.constants import (XMSG_SAMPLE_UNDETECTED,
                                               ERROR_CODE_SAMPLE_NOT_DETECTED)


class TestInrSampleAddedAndRemoved(BaseTestInr):

    
    def inr_setup_no_patient_add_and_clear_sample(self,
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
        
        self.strip.clear_sample_detect_2()
        
        self.strip.clear_sample()
        
        self.wait_for_serial_output(XMSG_SAMPLE_UNDETECTED,
                                    timeout=10,
                                    test_step=True)
        
        
    def clear_sample_error_and_complete_to_end(self):
        self.wait_for_serial_output(UI_STRINGS.ERROR_INSUFFICIENT_SAMPLE_GUI,
                                    timeout=10,
                                    test_step=True)
        
        self.clear_error_and_complete_to_end()
        
    
    @staticmethod
    def _verify_test_error_code():
        """ A test result file contains error code if test fails.
            :return: true if test error code is 3504 - Sample not detected
        """

        tr_list = TestResultList().get_list_of_results()
        tr_list.sort(reverse=True)
        test_result_set = tr_list[0]

        tr_file = TestResultFile(test_result_set)

        return tr_file.tst_error_code == int(ERROR_CODE_SAMPLE_NOT_DETECTED)
    

    def test_INR_sample_no_longer_detected_on_strip(self):
        """INR System Test, sample no longer detected at strip
            
            This test runs through the INR assay until use error 042 is triggered.
            
            The test should read as follow:
                When a patient test is started
                When user has applied a sample when asked to
                When sample is no longer detected on the strip
                Use Error is triggered.
        """
        
        self.logging.info(
            '*** Test Start: Sample added but is no longer detected on strip - SRS-4526.')

        # Step 1 - Start a patient test and add sample.
        # Sample is cleared and no longer detected in channel.
        self.inr_setup_no_patient_add_and_clear_sample()

        # Steps 2 - Wait for GUI Error 042 and complete to end.
        self.clear_sample_error_and_complete_to_end()

        # Step 3 - Verify that test result contains error code 3504.
        assert self._verify_test_error_code(), "Expected Test Error Code 3504."

        self.logging.info(
            '*** Test Completed: Sample added but is no longer detected on strip - SRS-4526.')
