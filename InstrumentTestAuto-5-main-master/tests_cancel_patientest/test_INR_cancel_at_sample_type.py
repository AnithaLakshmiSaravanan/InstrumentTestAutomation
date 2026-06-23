'''
Created on 13th Dec 2018

@author: AD
'''

from __future__ import absolute_import

from framework.config.ui_strings import UI_STRINGS
from framework.inr.base_test_inr import BaseTestInr

from framework.assay_general.constants import ANIM_MED_WAIT, ANIM_MIN_WAIT, SCH_STATE_IDLE


class TestINRCancelatSampleType(BaseTestInr):
    '''Cancel from Sample Type selection popup, check that it is handled correctly 
    '''

    
        
    def _complete_and_back_on_home_screen(self):
        ''' remove strip and close the door
            instrument display home screen
        '''
        self.remove_strip_and_close_door()
        self.wait_for_serial_output("NAME:SCRN_HOME", test_step=True)


    def _cancel_on_sample_type(self):
        ''' - press cancel on select sample type screen
        '''
        self.wait_for_serial_output(UI_STRINGS.SELECT_SAMPLE_TYPE_SCREEN, test_step=True)

        self.touch_ui_object(self.po.popups.cancel_button_select_sample_type)
        assert self.wait_for_serial_output(UI_STRINGS.REPLACE_TEST_STRIP, test_step=True), 'Failed to Cancel Test'

        self.touch_ui_object(self.po.popups.yes_button_ct)
        assert self.wait_for_serial_output(SCH_STATE_IDLE ,test_step=True), 'Failed to change state after YES pressed'

        
    def test_INR_cancel_at_sample_type(self):
        '''This test verifies that software handles cancel event when user press cancel button 
           on sample type screen.
           This test is to verify INR workflow.(there is no SRS regarding this test scenario)
        '''
        self.log_start('*** Test Start: test_INR_cancel_at_sample_type')
        self.logging.info(
            '*** Test Start: INR Cancellation ')
        
        self.do_login_user()
        self._select_patient_test_from_home_screen()
        
        # Add No patient details
        self._add_patient_details()
        self._open_door_and_insert_strip()
        # press cancel button on select sample type
        self._cancel_on_sample_type()
        self._complete_and_back_on_home_screen()
        
        self.logging.info(
            '*** Test Complete: INR Cancellation ')
