'''
Created on 7TH MAY 2019

Test to verify a part of TC-37

The LOT file is corrupted in a way that the header is invalid.

If an invalid LOT file is supplied to the instrument
The instrument displays error 109 and asks for a valid LOT file.
If a valid LOT file is not provided a test is not performed.

SRS-3777
INRP-008 and INRP-012

Ref: S-RD-DOUT-00080

@author: TP
'''

from __future__ import absolute_import
import traceback

from framework.inr.base_test_inr import BaseTestInr

from framework.assay_general.constants import (LOT_DIRECTORY, LOT_FILE, SCH_FILE_FOUND, MODAL_ERROR_109_GUI, ANIM_MIN_WAIT)

# Time to wait for file upload to complete, in seconds.
FILE_UPLOAD_COMPLETE_SLEEP_TIME_SEC = 0.5

# File names of lot and script files.
LOT_FILE_CORRUPTED = "lot_1000243_CORRUPTED.lcf"

LOT_FILE_NAME = '\\{}\\{}'.format(LOT_DIRECTORY, LOT_FILE)


class TestInvalidLotFileErr109(BaseTestInr):
    '''Test for correct handling of valid, 
       invalid and incorrect Lot calibration files
       when a corrupted LOT file is sent to the instrument.
    '''


        
    def setup(self):
        """ Setup - Send Lot Files to the instrument.
        """
        super(TestInvalidLotFileErr109, self).setup()
        try:
            self._file_tx(LOT_FILE_CORRUPTED, LOT_DIRECTORY)
        except:
            self.logging.info("Writing lot files to Freya failure:\n{}".format(traceback.format_exc(2)))
            

    def teardown(self):
        """ Delete lot files from instrument.
        """
        try:
            self.delete_file(LOT_FILE_NAME)
        except:
            self.logging.info("Deleting lot and script files from Freya failure:\n{}".format(traceback.format_exc(2)))
            
            
    def _trigger_modal_error_109(self):
        return self.wait_for_serial_output(MODAL_ERROR_109_GUI,
                                           timeout = 10,
                                           test_step = True)
        
        
    def _clear_modal_error_109_and_abort_test(self):
        ''' clearing the Error Modal(109)
            cancel the test process
            removing the Strip
            closing the Door
            confirming that the rig returns to the home screen (idle mode)
        '''
        
        self.sleep(ANIM_MIN_WAIT)
        self.touch_ui_object(self.po.popups.cancel_install_button)
        self.sleep(ANIM_MIN_WAIT)
        
        # Remove strip and close the door.
        self.remove_strip_and_close_door()
        
        return self.wait_for_serial_output("NAME:SCRN_HOME", test_step=True)
    
    
    def inr_setup_modal_error_109(self):
        self.do_login_user()
        self._select_patient_test_from_home_screen()

        # Add No patient details.
        self._add_patient_details()

        self._wait_for_insert_strip_screen()

        self._open_the_door()
        
        # Insert a strip and look for LOT file in file system.
        self._insert_a_strip(SCH_FILE_FOUND)
        self.sleep(ANIM_MIN_WAIT)
        

    def test_invalid_lot_file_Err109(self):
        '''This test verify that instrument triggers error 109
         if user provide invalid LOT file to the instrument.
         (Invalid LOT file as in invalid header (SHA256 FAIL)
         
         This instrument does not verify GUI on device screen,
         it looks for Error 109 message on serial output data.
         When the error message is displayed the user is 
         prompted to supply a valid LOT file or the instrument
         will abort the test.
         
        '''
        
        self.logging.info(
            '*** Test Start: Invalid LOT File,  Error 109.')
        
        # Copy the appropriate Lot file from those available.
        self.copy_lot_file_command(LOT_FILE_CORRUPTED, LOT_FILE_NAME)
        self.sleep(FILE_UPLOAD_COMPLETE_SLEEP_TIME_SEC)
        
        self.inr_setup_modal_error_109()
        
        assert self._trigger_modal_error_109(), 'ERROR: Error 109 not displayed.'
            
        # Clear the error and complete to end
        assert self._clear_modal_error_109_and_abort_test(), 'ERROR: Failed to clear error and complete to end.'
        
        self.logging.info(
            '*** Test Complete: Invalid LOT File,  Error 109.')
