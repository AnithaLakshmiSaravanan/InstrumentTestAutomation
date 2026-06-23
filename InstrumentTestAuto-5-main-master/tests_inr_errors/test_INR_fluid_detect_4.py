'''
Created on 28 March 2019

@author: TP

'''

from __future__ import absolute_import
from framework.inr.base_test_inr import BaseTestInr
from framework.assay_general.TR_List import TestResultList
from framework.assay_general.TR_File import TestResultFile

from framework.inr.inr_constants import FMOV_BLADDER_ONE_TARGET_THREE
from framework.assay_general.constants import FMOV_COMMAND_ACCEPTED
from framework.page_objects.errors import ok_button_error038


class TestFluidNotDetectedFD4(BaseTestInr):

    
    def inr_setup_with_patient_details_no_fluid_move_sample_to_FD4(self,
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

        # wait for heating complete
        self.self_check_before_inr()
        
        self._add_sample()

        self._close_the_door()
        
        # This is the 1st mov after sample applied
        self.wait_for_serial_output(
            FMOV_BLADDER_ONE_TARGET_THREE,
            timeout=15,
            test_step=True,
        )
        
        self.strip.fluid_position_1_chan_1()
        
        # Step 1.b
        time_difference = self.get_response_time_for_fluid_error_message_038(FMOV_COMMAND_ACCEPTED)
        
        self.logging.info('Timeout is: {}'.format(time_difference))
        
        is_on_timeout = False
        
        # Step 1.c

        if (3.0 <= float(time_difference) < 4.0):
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
        

    def test_fluid_not_detected_FD4(self):
        '''INR Simulated Smoke Test, Low INR Range

        This test steps through the INR process to the point of
        getting a result on screen.

        The Test requires an instrumented device and strip.

        The strip detect sample detect and fluid detect points are controlled
        via the Pi breakout, the Strip used has a scanned image of the strip
        for edge detect and a barcode for the read.

        The UI is driven via the console touch command.

        This test could be read as::

                When a sample is provided and fluid has reached electrode FD4
                but does not reach electrode FD3 after the correct bladder move,
                Then a dialoge will pop up with Error 038 and test is aborted.
                The test passes if the timing between fluid command  FMOV and
                Error 038 being displayed is 3 seconds.

        '''
        
        self.logging.info(
            '*** Test Start: INR Simulated Smoke Test, Low INR Range, Fluid Not Detected on FD4 Electrode')
        
        # Step 1
        verdict = self.inr_setup_with_patient_details_no_fluid_move_sample_to_FD4()
        
        assert verdict, 'ERROR: Error not detected or timeout is incorrect'
        
        self.clear_error_and_complete_to_end(specific_error_button=ok_button_error038)
        
        # Step 2
        assert self._is_last_test_invalid(), "Expected invalid test result"
        
        self.logging.info('*** Test Completed: INR Simulated Smoke Test, Low INR Range, Fluid Not Detected On FD4 Electrode')
