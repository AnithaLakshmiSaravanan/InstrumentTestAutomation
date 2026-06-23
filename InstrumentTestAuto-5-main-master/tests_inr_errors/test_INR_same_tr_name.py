'''
Created on 3rd March 2020

This test verifies SRS-4556:

When saving a result to the file system,
the software shall verify that a file with
the same name does not already exist on the file system.

@author: LM
'''

from __future__ import absolute_import

import os

from framework.assay_general.TR_List import TestResultList
from framework.assay_general.constants import (
    ERROR_TESTRECORD_BAD_SEQ_NUM,
    WHOLE_BLOOD_FILTER)
from framework.config.ui_strings import UI_STRINGS
from framework.inr.base_test_inr import BaseTestInr
from framework.inr.inr_constants import (DIGIPOT_VALUES, LOWER_INR_TIMES)


class TestINRTestResultNameAlreadyExists(BaseTestInr):


    def run_INR(self,log_in=True,
                scan_lot_file=True):

        self.inr_setup_no_patient(log_in=log_in, scan_lot_file=scan_lot_file)

        verdict = self.run_inr_sequence_with_ohct( DIGIPOT_VALUES, LOWER_INR_TIMES, WHOLE_BLOOD_FILTER)

        return verdict


    def _add_next_test_result_file(self):
        '''returns True of False'''

        tr_list = TestResultList().get_list_of_results()
        tr_list.sort(reverse=True)
        test_result_set = tr_list[0] # returns the latest sequence number

        file_to_fetch="TR_{}.dat".format(test_result_set)
        directory='results'
        self.fetch_file_from_freya(file_to_fetch, '\\%s'%(directory))

        file_to_send="TR_{:05d}.dat".format(int(test_result_set)+1)
        os.rename(r'\%s\%s'%(directory,file_to_fetch),file_to_send)
        cmd=self.send_file_to_freya(file_to_send, directory)
        self.wait_for_serial_output(wait_for_value='File transfer complete', test_step=True, wrapped_command=cmd)

        self.logging.info("tr_list : ___ {}".format(tr_list))

        self.logging.info("test_result_set : ___ {}".format(test_result_set))

        return test_result_set


    def run_INR_and_catch_error(self,
                                log_in=True,
                                home_screen=True):

        # Log in
        if log_in:
            self.do_login_user()

        # Select test
        if home_screen:
            self._select_patient_test_from_home_screen()

        # Add No patient details
        self._leave_patient_details_form()
        self.wait_for_serial_output(UI_STRINGS.NO_PATIENT_DETAILS, timeout=3)
        self.sleep(0.5)
        self.touch_ui_object(self.po.popups.patient_confirm_button)

        error_found = self.wait_for_serial_output(ERROR_TESTRECORD_BAD_SEQ_NUM,
                                             test_step=False,
                                             timeout=30)

        return error_found

    def verify_correct_sequence_number(self, test_result_set):
        tr_list = TestResultList().get_list_of_results()
        tr_list.sort(reverse=True)
        test_result_set_1 = tr_list[0] # returns the latest sequence number
        self.logging.info('Previous sequence number was {}'.format(test_result_set))
        self.logging.info('New sequence number is {}'.format(test_result_set_1))

        return int(test_result_set_1)==(int(test_result_set)+2)


    def test_INR_test_result_name_already_exist(self):
        '''INR simulated smoke tests, verifying SRS-4556.
        
            This test verifies that the instrument correctly handles the
            situation when a new test result is created in the filesystem
            that already exists.
            
            The Test requires an instrumented device and strip.
            
            The strip detect sample detect and fluid detect points are controlled
            via the Pi breakout, the Strip used has a scanned image of the strip
            for edge detect and a barcode for the read.
            
            The UI is driven via the console touch command.
            
            When the instrument saves a test result on the file system,
            It should first check that a test result with the same name does not exist
            And indicate an error if a test result with the same name already exists
            Upon running a new test, the error is expected to have been clear and a test 
            result with the next sequence number be created 
                
        '''

        self.logging.info(
            '*** Test Start: INR simulated smoke test - verify test results name management.')

        # Step 1 run INR test 
        assert self.run_INR(), 'First INR test failed'

        self.complete_to_end()

        self.power_on_uut()

        # Step 2 add a test result without increasing the instrument sequence number
        test_result_set = self._add_next_test_result_file()

        # Step 3 Re-run INR test and catch error 3901, clear and complete test
        assert self.run_INR_and_catch_error(), 'Instrument failed to generate bad sequence number error '

        verdict = self.wait_for_serial_output(UI_STRINGS.ERROR_TEST_OPERATION_GUI,
                                              timeout=10)

        assert verdict, 'ERROR: Failed to report bad sequence number error to the GUI.'

        self.clear_error_and_complete_to_end(wait_for_test_screen=False, finish_from_test_result=False,
                                             open_the_door=False, remove_strip=False, close_door=False)

        self.power_on_uut()

        # Step 4 Re-Run INR test and verify that its test result file contains the correct test sequence number       
        assert self.run_INR(log_in=True, scan_lot_file=False), 'Second INR test failed'

        self.complete_to_end()

        self.sleep(5)

        assert self.verify_correct_sequence_number(test_result_set), 'Instrument failed to recover the bad sequence number error'

        self.logging.info(
            '*** Test Completed: INR simulated smoke test - verify test results name management.')
