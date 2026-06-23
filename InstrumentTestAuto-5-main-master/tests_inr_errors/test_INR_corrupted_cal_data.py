'''
Created on 12th of March 2020

This test verifies software requirement 4548.
This requirement states that the software shall abort
the test and report an error if the calibration data
in RAM is not valid.

@author: TP
'''

from __future__ import absolute_import
from framework.application import application
from framework.config.ui_strings import UI_STRINGS
from framework.inr.base_test_inr import BaseTestInr


WAIT_STR = 'RSP:{TYPE:DEV, STATUS:OK_STATUS'
CORRUPTED_CAL_DATA_ERROR = '(use MK_ID), err=3900'


class TestInrCalibrationDataCorrupted(BaseTestInr):


    def inr_setup_no_patient_corrupted_cal_data(self,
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

        result = self.wait_for_serial_output(CORRUPTED_CAL_DATA_ERROR,
                                             test_step=False,
                                             timeout=30)
        
        return result
        
    
    def test_INR_calibration_data_corrupted(self):
        '''INR Simulated Smoke Test, calibration data in RAM corrupted.

            This test steps sends a command to corrupt the optical
            calibration data and then tries to run an INR test.
            The software should report an error and abort the test.

            The Test requires an instrumented device and strip.

            The strip detect sample detect and fluid detect points are controlled
            via the Pi breakout, the Strip used has a scanned image of the strip
            for edge detect and a barcode for the read.

            The UI is driven via the console touch command.

            This test could be read as::
                Given the UUT is ready to measure INR 
                Given that the optical calibration
                data has been corrupted
                When a test is started
                then the software should report an
                error and abort the test.

        '''
        
        self.logging.info(
            '*** Test Start: INR simulated smoke test - Verifying SRS-4548.')
        
        cmd = application.dev_corrupt_caloptical()

        self.wait_for_serial_output(
            WAIT_STR,
            wrapped_command=cmd,
            test_step=True,
            timeout=25
        )

        result = self.inr_setup_no_patient_corrupted_cal_data()
        
        assert result, 'ERROR: Failed to report corrupted optical cal data error.'

        verdict = self.wait_for_serial_output(UI_STRINGS.ERROR_TEST_OPERATION_GUI,
                                              timeout=10)

        assert verdict, 'ERROR: ERROR: Failed to find Test Operation Error GUI.'
        
        self.complete_to_end_after_corrupted_data()
        
        self.logging.info(
            '*** Test Complete: INR simulated smoke test - Verifying SRS-4548.')
