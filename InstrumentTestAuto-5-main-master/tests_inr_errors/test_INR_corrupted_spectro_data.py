'''
Created on 11th of March 2020

This test verifies software requirements 4920 and 4921.
These requirements state that the software shall abort the
test and report an error if the spectrometer calibration data
in RAM is not valid and check that it is valid using a checksum.

@author: TP
'''

from __future__ import absolute_import
from framework.application import application
from framework.config.ui_strings import UI_STRINGS
from framework.inr.base_test_inr import BaseTestInr


WAIT_STR = 'RSP:{TYPE:DEV, STATUS:OK_STATUS'
CORRUPTED_SPECTRO_DATA_ERROR = 'ERROR: SCH st=4, ev=SCH_DX_APP_TEST_PREPARE_ACK, err=1527'


class TestInrSpectroCalibrationDataCorrupted(BaseTestInr):


    def inr_setup_no_patient_corrupted_spectro_data(self,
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

        result = self.wait_for_serial_output(CORRUPTED_SPECTRO_DATA_ERROR,
                                             test_step=False,
                                             timeout=30)
        
        return result
        
    
    def test_INR_spectro_calibration_data_corrupted(self):
        '''INR Simulated Smoke Test, spectrometer calibration data corrupted.

            This test steps sends a command to corrupt the spectrometer 
            calibration data and then tries to run an INR test.
            The software should report an error and abort the test.
            
            The test will then run another INR test without corrupting
            the spectrometer calibration data and that test should run
            successfully.

            The Test requires an instrumented device and strip.

            The strip detect sample detect and fluid detect points are controlled
            via the Pi breakout, the Strip used has a scanned image of the strip
            for edge detect and a barcode for the read.

            The UI is driven via the console touch command.

            This test could be read as::
                Given the UUT is ready to measure INR 
                Given that the spectrometer calibration
                data has been corrupted
                When a test is started
                then the software should report an
                error and abort the test.

        '''
        
        self.logging.info(
            '*** Test Start: INR simulated smoke test - Verifying SRS-4920 and SRS-4921.')
        
        cmd = application.dev_corrupt_calspectro()

        self.wait_for_serial_output(
            WAIT_STR,
            wrapped_command=cmd,
            test_step=True,
            timeout=25
        )

        result = self.inr_setup_no_patient_corrupted_spectro_data()
        
        assert result, 'ERROR: Failed to report corrupted spectro cal data error.'

        verdict = self.wait_for_serial_output(UI_STRINGS.ERROR_TEST_OPERATION_GUI,
                                              timeout=10)

        assert verdict, 'ERROR: Failed to find Test Operation Error GUI.'
        
        self.complete_to_end_after_corrupted_data()
        
        self.logging.info(
            '*** Test Complete: INR simulated smoke test - Verifying SRS-4920 and SRS-4921.')
