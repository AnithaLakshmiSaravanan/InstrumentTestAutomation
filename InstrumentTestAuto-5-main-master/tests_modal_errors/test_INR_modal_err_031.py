'''
Created on 15th May 2019

Test to verify:
SRS 3216: The software shall read the Test Strip's Lot Number and sequence number from the barcode
          of the test strip inserted into the instrument.
SRS 3813: The software shall verify that the "LOT Number" parameter matches the Lot Number in the filename
          of the Lot file before using it in a measurement.
INRP 006: The Instrument shall read the lot number and sequence number of the Test from the barcode on the Test Strip.

NOTE: LOT file with different LOT file number than on the instrument strip has to be manually installed.

@author: TP
'''


from __future__ import absolute_import

from framework.assay_general.constants import (MODAL_ERROR_031_GUI, ANIM_MIN_WAIT)
from framework.config.ui_strings import UI_STRINGS
from framework.inr.base_test_inr import BaseTestInr


LOT_INR_5000008 = "inr_binaries/assay_processing_lcfs/Master_INR_5000008.lct"


class TestInrModalErr031(BaseTestInr):
    ''' Test to verify a part of TC-291 
        - This is a HYBRID test as the LOT file with incorrect LOT file number has to be manually installed.
        - This test verifies that the test strip number matches the LOT file number.
        - This test verifies that if the test strip number and LOT file number do not match - the software
          will not perform a test.
    '''
    
    
    def _trigger_modal_error_031(self):
        return self.wait_for_serial_output(MODAL_ERROR_031_GUI,
                                           timeout = 10,
                                           test_step = True)
        
        
    def _clear_modal_error_031(self):
        self.sleep(ANIM_MIN_WAIT)
        self.touch_ui_object(self.po.errors.ok_button_error031)
        self.sleep(ANIM_MIN_WAIT)
        
        
    def inr_setup_modal_error_031(self):
        self.do_login_user()
        
        self._select_patient_test_from_home_screen()

        # Add No patient details
        self._add_patient_details()

        self._wait_for_insert_strip_screen()
        
        self._open_the_door()
        
        self._insert_a_strip(UI_STRINGS.ADD_LOT_MODAL)
        
        self.sleep(ANIM_MIN_WAIT)
        
        # press manual install button
        self.touch_ui_object(self.po.popups.manual_install_button)
        
        
    def test_INR_modal_error_031(self):
        '''INR Simulated Smoke Test, Low INR Range

        This test steps through the INR process till a modal error is generated.

        The error here is triggered by trying to install a LOT file with a
        
        LOT file number that does not match the test strip number.

        The Test requires an instrumented device and strip.

        The strip detect sample detect and fluid detect points are controlled
        via the Pi breakout, the Strip used has a scanned image of the strip
        for edge detect and a barcode for the read.

        The UI is driven via the console touch command.

        This test could be read as::

            Given the UUT is running an INR assay 
            Given the strip has been inserted
            When a LOT file with LOT file number
            that does not match the test strip
            is installed
            Then a modal error 031 pop up is 
            displayed and the test is aborted.        

        '''
        
        assert self.overwrite_and_program_new_lot_file(lct_file_path=LOT_INR_5000008), 'Error programming new tag.'
        
        self.power_on_uut()
        
        self.logging.info(
            "***Test Start: Verifying Modal Error 031.")
        
        # Manually install a LOT file with different LOT file number than the strip.
        self.inr_setup_modal_error_031()
        
        # Looking for Modal Error 031 for lot file nr - test strip mis match.
        assert self._trigger_modal_error_031(), 'ERROR: Modal error 031 not found'
        
        # Clearing Modal Error 031.
        self._clear_modal_error_031()
        
        self.logging.info(
            "*** Test Complete: Test Complete: Verifying Modal Error 031.")
