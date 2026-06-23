"""
Testing Patient test is aborted if there is no LUT in the LOT file
and implemented

Created on 29 April 2019
@author: TP/DH
"""

from __future__ import absolute_import

import re

from framework.assay_general.constants import (ERROR_LOTFILE_INVALID, ERROR_CODE_INVALID_LOTFILE)
from framework.config.ui_strings import UI_STRINGS
from framework.inr.base_test_inr import BaseTestInr
from framework.inr.inr_constants import INR_HEADER_FILE

MINIMAL_PAUSE = 1.5
# Expected counts from LCF 'Number Assay Calibration Curves' attribute
EXPECTED_CURVES_HCT = 1  # For HCT (Assay Index 1)
EXPECTED_CURVES_INR = 2  # For INR (Assay Index 2)

# File names of lot and script files.
HCT_NO_LUT_BLOCK = "inr_binaries/assay_processing_lcfs/Master_INR_1000243_no_HCT_LUT_block.lct"
INR_NO_LUT_BLOCK = "inr_binaries/assay_processing_lcfs/Master_INR_1000243_no_INR_LUT_block.lct"

ASSAY_NR_HCT = 0
ASSAY_NR_INR = 1


class TestInrLotLookupTablePresent(BaseTestInr):
    """Test to verify lot lookup table present
    POC-4515

    Details of Lot file format are given in doc: 8256 0535

    Lot files can be modified with the Lot File Generator Program: LotCalGenerator
    Within the program load a generic lot file with sensible defaults and modify the following value to create test
    cases:
    Lot Specific Information > Assay Calibration Parameters > Table - REMOVE BLOCK
    Note that the Lot file needs to be correctly signed and must use the correct number to correspond to the strip.
    For instance if the strip number is 1000243203224 the lot file should be 1000243.
    Also the sequence of applying a lot file from the NFC tag is different from manually uploading the Lot file. In
    particular, when a Lot file is read from an NFC tag a SHA-256 hash is computed automatically and appended. This hash
    is missing from the manually uploaded file so must be added manually. Further details can be found in doc:
    8256 1123a Lot File Encryption and Authentication Design Description.docx
    """

    @classmethod
    def setup_class(cls):
        pass  # The normal setup procedure will be performed for every test
    
    @classmethod
    def teardown_class(cls):
        pass  # the normal teardown procedure will be performed for every test
    
    
    def setup(self):
        """ Setup lot files on instrument.
        We use the same script file in each case. Need to paused between sending each file to ensure the operation is
        complete.
        """
        super(TestInrLotLookupTablePresent, self).setup_class(nfc_tag='', nfc_fail_hard=False)
        super(TestInrLotLookupTablePresent, self).setup()
            

    def teardown(self):
        """ Delete lot files from instrument.
        """
        super(TestInrLotLookupTablePresent, self).teardown_class()


    def _read_calibration_lot_file(self, retry=True):
        _serOut = bytearray()
        self.sleep(MINIMAL_PAUSE)
        if retry:
            self.touch_ui_object(self.po.popups.manual_install_button)

            _serOut = self.wait_for_serial_output("SCH_STATE_LOT_FETCH_NFC_SCAN",
                                                  test_step=True)
        else:
            self.touch_ui_object(self.po.errors.ok_button_error003)
     
    def _open_door_and_insert_strip(self, scan_lot_file=True):
        """
        Handles strip insert and lot file read sequence. This first waits for a UI Event,
        `INSERT_STRIP_SCREEN`, then opens the door, and inserts the strip. Also based on the `scan_lot_file`
        argument, this will also read lot file and stores it in SD card.

        Args:
            scan_lot_file (bool): Indicate whether the lot file to be read in this sequence
                                    (default: True)
        """
        self._wait_for_insert_strip_screen()

        self._open_the_door()

        # Insert Strip
        if scan_lot_file:
            self._insert_a_strip_and_read_lot_file()
        else:
            self._insert_a_strip("XMSG_STRIP_DETECTED")
    
    
    def _insert_a_strip_and_read_lot_file(self):

        self._insert_a_strip(UI_STRINGS.ADD_LOT_MODAL)

        self._read_calibration_lot_file()



    def _read_invalid_calibration_lot_file(self, assay_nr, expected_curves):
        assay_missing_cal_curve = fr"ASSAY (\d+) - Expected {expected_curves} Total Calibration Curves, found 0 Standard and 0 Sub-Lot."
        missing_lut_block = False
        
        output = self.wait_for_serial_output(ERROR_LOTFILE_INVALID,
                                             timeout=10,
                                             test_step=True)
        
        output_lines = output.replace("\r", "").split("\n")
        for line in output_lines:
            if line.startswith('ERROR'):
                m = re.search(assay_missing_cal_curve, line)
                if m:
                    assay_nr_found = float(m.group(1))
                    if assay_nr_found == assay_nr:
                        missing_lut_block = True

        assert missing_lut_block, f"Assay {assay_nr} did not report expecting {expected_curves} curves as required."
    
    
    def _clear_invalid_lotfile_error_and_complete_to_end(self):
        
        self.wait_for_serial_output(ERROR_CODE_INVALID_LOTFILE,
                                    timeout=5,
                                    test_step=True)
        
        self.touch_ui_object(self.po.popups.cancel_install_button)
        
        
    def inr_setup_no_patient_invalid_lotfile(self,
                                             log_in=True,
                                             home_screen=True,
                                             scan_lot_file=True,
                                             patient_id=None,
                                             first_name=None,
                                             last_name=None):

        # Log in
        if log_in:
            self.do_login_user()

        # Select test
        if home_screen:
            self._select_patient_test_from_home_screen()

        # Add No patient details
        self._add_patient_details(patient_id, first_name, last_name)
        
        self._open_door_and_insert_strip(scan_lot_file=scan_lot_file)

                    

    def test_INR_assay_no_INR_LUT_block(self):
        '''
        This test steps through the INR process to the point of
        getting an error when the instrument tries to
        use a LOT file that contains no LUT.
        The instrument then aborts the test.

        The Test requires an instrumented device and strip.

        The strip detect sample detect and fluid detect points are controlled
        via the Pi breakout, the Strip used has a scanned image of the strip
        for edge detect and a barcode for the read.

        The UI is driven via the console touch command.

        This test could be read as::
            After starting to run an INR sequence
            with a modified LOT file with NO INR/HCT LUT
            the instrument displays an error and does
            not display a valid INR result on screen.

        .. note:: This test does not validate the actual result it merely
                  registers that a result was returned.

        '''
        assert self.overwrite_and_program_new_lot_file(lct_file_path= INR_NO_LUT_BLOCK), 'Error programming new tag.'
        self.power_on_uut()
        
        self.logging.info(
            '*** Test Start: Verify instrument aborts test if there is no INR LUT in LOT file.')
        
        self.logging.info('*** AUTOMATED_TEST_LOG_TRACE: Setting up invalid lot file Start')
        self. inr_setup_no_patient_invalid_lotfile()
        self.logging.info('*** AUTOMATED_TEST_LOG_TRACE: Reading invalid calibration file Start')
        self._read_invalid_calibration_lot_file(ASSAY_NR_INR, EXPECTED_CURVES_INR)

        self.logging.info('*** AUTOMATED_TEST_LOG_TRACE: Clearing invalid lot file Start')
        self._clear_invalid_lotfile_error_and_complete_to_end()
        
        self.logging.info(
            '*** Test Complete:  Verify instrument aborts test if there is no INR LUT in LOT file.')
        
   
    def test_INR_assay_no_HCT_LUT_block(self):
        '''
        This test steps through the INR process to the point of
        getting an error when the instrument tries to
        use a LOT file that contains no LUT.
        The instrument then aborts the test.

        The Test requires an instrumented device and strip.

        The strip detect sample detect and fluid detect points are controlled
        via the Pi breakout, the Strip used has a scanned image of the strip
        for edge detect and a barcode for the read.

        The UI is driven via the console touch command.

        This test could be read as::
            After starting to run an INR sequence
            with a modified LOT file with NO INR/HCT LUT
            the instrument displays an error and does
            not display a valid INR result on screen.

        .. note:: This test does not validate the actual result it merely
                  registers that a result was returned.

        '''
        assert self.overwrite_and_program_new_lot_file(lct_file_path= HCT_NO_LUT_BLOCK), 'Error programming new tag.'
        self.power_on_uut()
        
        self.logging.info(
            '*** Test Start: Verify instrument aborts test if there is no HCT LUT in LOT file.')
        
        self. inr_setup_no_patient_invalid_lotfile()
        
        self._read_invalid_calibration_lot_file(ASSAY_NR_HCT, EXPECTED_CURVES_HCT)
        
        self._clear_invalid_lotfile_error_and_complete_to_end()
        
        self.logging.info(
            '*** Test Complete:  Verify instrument aborts test if there is no HCT LUT in LOT file.')
