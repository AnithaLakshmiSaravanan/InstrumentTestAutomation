"""
Testing No LOT Cal Curve for selected sample

If a look up table is not available in the lot file for the assay to be measured 
and the selected sample type the software shall abort the patient test.

Created on 20th May
@author: TP/DH
"""

from __future__ import absolute_import
import re

from framework.assay_general.constants import (ERROR_LOTFILE_INVALID, ERROR_CODE_INVALID_LOTFILE)
from framework.inr.base_test_inr import BaseTestInr, MINIMAL_PAUSE
from framework.inr.inr_constants import INR_HEADER_FILE

# File names of lot and script files.
HCT_NO_LUT_FOR_FINGERSTICK = "inr_binaries/assay_processing_lcfs/Master_INR_1000243_HCT_no_fingerstick_sample.lct"
INR_NO_LUT_FOR_FINGERSTICK = "inr_binaries/assay_processing_lcfs/Master_INR_1000243_INR_no_fingerstick_sample.lct"

ASSAY_NR_HCT = 0
ASSAY_NR_INR = 1


class TestInrSampleLotCalCurveAbsent(BaseTestInr):
    """Test to verify test aborted if sample lot file not present
    POC-5100

    Details of Lot file format are given in doc: 8256 0535

    Lot files can be modified with the Lot File Generator Program: LotCalGenerator
    Within the program load a generic lot file with sensible defaults and modify the following value to create test
    cases:
    Lot Specific Information > Assay Calibration Parameters > Sample Type > Unpick Fingerstick as sample type.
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
        super(TestInrSampleLotCalCurveAbsent, self).setup_class()
        super(TestInrSampleLotCalCurveAbsent, self).setup()
            

    def teardown(self):
        """ Delete lot files from instrument.
        """
        super(TestInrSampleLotCalCurveAbsent, self).teardown_class()
        
        
    def _read_invalid_calibration_lot_file(self, assay_nr):
        assay_missing_cal_curve = r"ASSAY (\d+) - Missing calibration curve"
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
                        
        return missing_lut_block
    
    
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


    def _read_calibration_lot_file(self, retry=True):
        _serOut = bytearray()

        if retry:
            self.touch_ui_object(self.po.popups.manual_install_button)

            _serOut = self.wait_for_serial_output("SCH_STATE_LOT_FETCH_NFC_SCAN",
                                                  test_step=True)

            self.wait_for_serial_output('Lot file 1000243 parsing failure (ERROR_LOTFILE_INVALID)')

        else:
            self.touch_ui_object(self.po.errors.ok_button_error003)
        

    def test_INR_assay_lot_lut_absent_HCT_no_fingerstick_sample(self):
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
            with a modified LOT file with no fingerstick
            sample ticked for HCT LUT in Assay Calibration Parameters
            the instrument displays an Error and reports an invalid
            lot file when the lot file is manually installed
            because each sample selected does not have a LUT.

        .. note:: This test does not validate the actual result it merely
                  registers that a result was returned.

        '''
        # Copy the appropriate Lot file from those available.
        assert self.overwrite_and_program_new_lot_file(lct_file_path= HCT_NO_LUT_FOR_FINGERSTICK), 'Error programming new tag.'
        self.power_on_uut()
        
        self.logging.info(
            '*** Test Start: Verify instrument aborts test if LUT for HCT is not linked to sample chosen.')

        self. inr_setup_no_patient_invalid_lotfile()
        
        self._read_invalid_calibration_lot_file(ASSAY_NR_HCT)
        
        self._clear_invalid_lotfile_error_and_complete_to_end()
        
        self.logging.info(
            '*** Test Complete: Verify instrument aborts test if LUT for HCT is not linked to sample chosen.')
        

    def test_INR_assay_lot_lut_absent_INR_no_fingerstick_sample(self):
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
            with a modified LOT file with no fingerstick
            sample ticked for INR LUT in Assay Calibration Parameters
            the instrument displays an Error and reports an invalid
            lot file when the lot file is manually installed
            because each sample selected does not have a LUT.

        .. note:: This test does not validate the actual result it merely
                  registers that a result was returned.

        '''
        # Copy the appropriate Lot file from those available.
        assert self.overwrite_and_program_new_lot_file(lct_file_path= INR_NO_LUT_FOR_FINGERSTICK), 'Error programming new tag.'
        self.power_on_uut()
        
        self.logging.info(
            '*** Test Start: Verify instrument aborts test if LUT for INR is not linked to sample chosen.')
        
        self. inr_setup_no_patient_invalid_lotfile()
        
        self._read_invalid_calibration_lot_file(ASSAY_NR_HCT)
        
        self._clear_invalid_lotfile_error_and_complete_to_end()
        
        self.logging.info(
            '*** Test Complete: Verify instrument aborts test if LUT for INR is not linked to sample chosen.')
