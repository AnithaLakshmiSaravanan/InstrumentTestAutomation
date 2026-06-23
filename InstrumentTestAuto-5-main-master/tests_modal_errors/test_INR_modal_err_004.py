'''
Created on 31TH mAY 2018

@author: LM
'''
from __future__ import absolute_import

from framework.config.ui_strings import UI_STRINGS
from framework.test.nottest import nottest

from framework.inr.base_test_inr_with_persistent_data import BaseTestInr_with_persistent_data

from framework.inr.inr_constants import DIGIPOT_VALUES, LOWER_INR_TIMES
from framework.assay_general.constants import MODAL_ERROR_004_GUI, INSERT_STRIP_SCREEN, HEATING_TST_STRP_SCREEN, \
                                            SCH_STATE_IDLE, LOT_FILE, ANIM_MIN_WAIT, WHOLE_BLOOD_FILTER

EXPECTED_NUM_RESULTS = 2
PAUSE_FOR_BREATH = 1

OK_STATUS = 0
ERROR_ASSAY_NOT_PERFORMED = 2403
ERROR_ERRMON_SAMPLE_DETECTED = 3503


class TestInrModalErr004(BaseTestInr_with_persistent_data):

    def setup(self):
        super(TestInrModalErr004, self).setup(EXPECTED_NUM_RESULTS)

    def inr_no_patient_err_004_case_1(self, log_in=True, scan_lot_file=True):
        self.logging.info('*** Test Start: INR err 004')
        
        self.inr_setup_with_patient_user_setup(log_in, scan_lot_file)
    
    @nottest
    def complete_inr_test_setup(self):
        self.sleep(ANIM_MIN_WAIT)
        self._turn_on_led_for_edge_detect()

        # select top sample item
        self.touch_ui_object(self.po.popups.select_fingerstick)
        self.wait_for_serial_output(UI_STRINGS.CONFIRM_TST_SAMPLE_TYPE_SCREEN,test_step = True)

        # confirm selection
        self.touch_ui_object(self.po.popups.confirm_button)
    
    
    def cause_and_clear_modal_error_004(self):
        # trigger error
        assert self.wait_for_serial_output(
            MODAL_ERROR_004_GUI,
            timeout=30,
            test_step=True,
            wrapped_command=self.strip.add_sample)
        
        self.sleep(PAUSE_FOR_BREATH)
        self.touch_ui_object(self.po.errors.ok_button_error004)
        self._wait_for_test_result_screen()
        self._select_finish_from_test_results_screen()
        self.wait_for_serial_output(SCH_STATE_IDLE, test_step=True)
        self.wait_for_serial_output(INSERT_STRIP_SCREEN,test_step = True)
        self.remove_strip_and_close_door()
        
        assert self._wait_for_home_screen()
    
    
    def test_modal_err_004_use_case_1(self):
        '''INR Simulated Smoke Test, Low INR Range, modale error 004 case 1: sample in strip
        
        This test steps through the INR process till a modal error is generated.
        
        The error here is triggered by applying a sample before authorised
        
        The Test requires an instrumented device and strip.
        
        The strip detect sample detect and fluid detect points are controlled
        via the Pi breakout, the Strip used has a scanned image of the strip
        for edge detect and a barcode for the read.
        
        The UI is driven via the console touch command.
        
        This test could be read as::
            
            Given the UUT is running an INR assay
            When the strip already contains a sample
            Then a modal error pop up is displayed and the test is aborted
        '''
        self.log_start('test_modal_error_004 use case 1')
        self.logging.info('*** Test Start: INR, modal error 004, use case 1')
        
        # run assay and generate err 004 case 1
        self.inr_no_patient_err_004_case_1()
        
        self.wait_for_serial_output(HEATING_TST_STRP_SCREEN,test_step = True)
        
        # Read the Lot_File Data
        self.read_the_lot_file()
        
        # Get the Optical Cal Values from the EEPROM
        self.read_the_optical_calibration_data()
        
        # cause modal error 004 and clear it
        self.cause_and_clear_modal_error_004()
        
        self.save_results_files()
        
        # perform INR in order to verify that it passes following the error
        self.inr_setup_no_patient(log_in=False, scan_lot_file=False)
        inr_result = self.run_inr_sequence_with_ohct(DIGIPOT_VALUES,
                                                     LOWER_INR_TIMES,
                                                     WHOLE_BLOOD_FILTER)
        self.complete_to_end()
        assert inr_result, "failed to find INR result"
        
        self.save_results_files()
        self.check_delete_lot_file(LOT_FILE)
        self.logging.info('*** Test Complete: INR, modal error 004, use case 1')
        #self.sleep(ANIM_MIN_WAIT)
    
    
    def test_verify_test_outputs(self):
        self.logging.info(".... Test Start: test_verify_test_outputs ....")
        test_passed = True
        srs_id = "Modal_Error_004"
        self.srs_check_initialization(srs_id)
        
        tr1File = self.test_result_sets[0]["trFile"]
        tr2File = self.test_result_sets[1]["trFile"]
        
        test_passed = self.check_result(tr1File.tst_error_code != ERROR_ERRMON_SAMPLE_DETECTED,
                                        "{}: expected Test 1 to have error ERROR_ERRMON_SAMPLE_DETECTED, error code reported : {}",
                                        (srs_id, tr1File.tst_error_code),
                                        test_passed)
        
        test_passed = self.check_result(tr2File.tst_error_code not in (OK_STATUS, ERROR_ASSAY_NOT_PERFORMED),
                                        "{}: Test 2 unexpectedly reported an error code: {}",
                                        (srs_id, tr2File.tst_error_code),
                                        test_passed)
        
        assert test_passed, "Failed Requirement {}".format(srs_id)
    

