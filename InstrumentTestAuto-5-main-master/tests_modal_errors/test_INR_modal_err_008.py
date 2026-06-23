'''
Created on 31TH mAY 2018

@author: LM
'''


from __future__ import absolute_import
from framework.inr.base_test_inr import BaseTestInr

from framework.inr.inr_constants import DIGIPOT_VALUES, LOWER_INR_TIMES
from framework.assay_general.constants import (PATIENT_DETAIL_SCREEN, ANIM_MIN_WAIT, MODAL_ERROR_008_GUI,
                                               WHOLE_BLOOD_FILTER)

MINIMAL_PAUSE = 1


class TestInrModalErr008(BaseTestInr):
    
    def _trigger_modal_error_008(self):
        patient_test_button = self.po.home_screen.patient_test_button
        return self.wait_for_serial_output( MODAL_ERROR_008_GUI,
                                            timeout=10,
                                            test_step=True,
                                            wrapped_command=self.touch_ui_object(patient_test_button))
    
    
    def _clear_error_008(self):
        self.sleep(ANIM_MIN_WAIT)
        self.touch_ui_object(self.po.errors.ok_button_error008)
        self.sleep(MINIMAL_PAUSE)
    
    
    def test_INR_low_smoke_modal_err_008(self):
        '''INR Simulated Smoke Test, Low INR Range, modal error 008 (Door state incorrect when logging)
        
        This test steps through the INR process till a modal error is generated.
        
        The error here is triggerred by opening the UUT door before authorised
        
        The Test requires an instrumented device and strip.
        
        The strip detect sample detect and fluid detect points are conterolled
        via the Pi breakout, the Strip used has a scanned image of the strip
        for edge detect and a barcode for the read.
        
        The UI is driven via the console touch command.
        
        This test could be read as::
            
            Given the UUT is open
            Given the UUT is displaying the LOGIN1 screen 
            When login is attempted
            Then a modal error pop up is displayed prompting the user to close the door before continuing
            Then the uut displys the HOME screen
            
        '''
        self.log_start('test_modal_error_008')
        self.logging.info(
            '*** Test Start: INR Simulated Smoke Test, Modal Error 008')
        
        self.do_login_user()
        
        self._open_the_door()
        
        # Trigger modal
        assert self._trigger_modal_error_008()
        
        # press OK button on modal err
        self._clear_error_008()
        
        # close door
        self._close_the_door()
        
        self.wait_for_serial_output(PATIENT_DETAIL_SCREEN,  test_step = True)
        self.inr_setup_no_patient(log_in=False, home_screen=False, scan_lot_file=True)
        
        verdict = self.run_inr_sequence_with_ohct(DIGIPOT_VALUES, LOWER_INR_TIMES,
                                                  WHOLE_BLOOD_FILTER)
        
        self.complete_to_end()
        
        assert verdict, 'INR failed to generate result'
        
        self.logging.info(
            '*** Test Complete: INR Simulated Smoke Test, Modal Error 008')
