"""
Testing HCT calibration LUT is fetched from 
the LOT file and implemented

Verifying INRP 113
Ref: S-RD-DOUT-00080 R3

Created on 29 Mar 2019
@author: TP/DH
"""


from __future__ import absolute_import
from framework.inr.calculations import BaseTestCalculations
from framework.assay_general.Audit_Log_Mes_File import AuditLogFile
from framework.assay_general.constants import LOT_FILE_ONE, WHOLE_BLOOD_FILTER, AUDITLOG, ERROR_NO_LUT_TABLE
from framework.inr.inr_constants import DIGIPOT_VALUES, LOWER_INR_TIMES, INR_HEADER_FILE

# File names of lot and script files.
HCT_CHANGED_LUT = "inr_binaries/assay_processing_lcfs/Master_INR_1000243_HCT_changed_LUT.lct"
HCT_NO_LUT = "inr_binaries/assay_processing_lcfs/Master_INR_1000243_HCT_LUT_zero.lct"


class TestInrLotHctTableUsed(BaseTestCalculations):
    """Test to verify LOT HCT table is used
    POC-4635

    Details of Lot file format are given in doc: 8256 0535

    Lot files can be modified with the Lot File Generator Program: LotCalGenerator
    Within the program load a generic lot file with sensible defaults and modify the following value to create test
    cases:
    Lot Specific Information > Assay Calibration Parameters > Table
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
        super(TestInrLotHctTableUsed, self).setup_class()
        super(TestInrLotHctTableUsed, self).setup()
            

    def teardown(self):
        """ Delete lot files from instrument.
        """
        super(TestInrLotHctTableUsed, self).teardown_class()
        

    def _get_HCT_calibration_values(self):
        """ Parse the auditlog file and return the calibration parameters.
        
        """

        # Get the last audit file from the logfiles dir and extract the result information from it
        # Get the latest .MES file from the logfiles directory
        HCT_calibration_values = []
        
        MES_file_name = self.get_highest_MES_file_name()
        
        try:
            if MES_file_name > 0:
                FS = AuditLogFile(AUDITLOG, MES_file_name)
                HCT_calibration_values = FS.get_HCT_LUT()
                assert (len(HCT_calibration_values) != 0)
                
        except AssertionError:
            self.logging.error('.MES file not found or HCT calibration values could not be extracted.')
        
        return HCT_calibration_values
    
    
    def _compare_calibration_values(self, cal_val_norm, cal_val_changed):
        not_same = False
        
        if cal_val_norm[0] != cal_val_changed[0]:
            not_same = True
                
        return not_same
        
    
    def test_INR_assay_HCT_LUT(self):
        '''INR Simulated Smoke Test, Verifying Clot Time calculations
        This test steps through the INR process to the point of getting 
        a result on screen and verifies if the calculations of the clot time and INR are correct

        The Test requires an instrumented device and strip.

        The strip detect sample detect and fluid detect points are controlled
        via the Pi breakout, the Strip used has a scanned image of the strip
        for edge detect and a barcode for the read.

        The UI is driven via the console touch command.

        This test could be read as::
        
            After running a successful INR sequence
            The instrument uses the HCT calibration 
            curve LUT from the LOT file to get the
            HCT value out after running a successful
            INR sequence.
            
            Lot file with HCT calibration values 1:1.
            
            The HCT value from UUT matches the
            HCT value calculated by the test.
            
            Current LOT file is deleted and another
            INR sequence is run with a LOT file with
            changed HCT calibration LUT.
            The instrument will use the changed values
            from the new LOT file to get the HCT value
            out after running a successful INR sequence.
            The HCT value from UUT matches the
            HCT value calculated by the test.
            
            Lot file with HCT calibration values 2:3.
            
            The test passes if the tests use different
            LOT files, that is, the HCT LUT calibration
            values have been changed between tests.
            
            Finally the modified LOT file is deleted and
            a new LOT file with an empty HCT LUT is sent
            to the instrument.
            When the instrument tries to apply the empty
            HCT LUT to calibrate the HCT value, an error
            is displayed and the instrument aborts test.


        '''

        self.logging.info(
            '*** Test Start: Verify HCT value calibrated using LOT cal file LUT for HCT assay.')
        
        self.logging.info('Testing: Using 1:1 ratio HCT LUT')
        
        # Step 1 - Running INR sequence with non modified LOT calibration file (1:1 ratio HCT LUT)
        # Valid INR result is expected.
        self.inr_setup_no_patient()
        
        verdict = self.run_inr_sequence_with_ohct(
            DIGIPOT_VALUES, LOWER_INR_TIMES, WHOLE_BLOOD_FILTER)
        
        assert verdict, 'INR failed to generate result'
        
        self.complete_to_end()
            
        result = self.verify_calculations(clotTime_only = False)
        assert result, 'Failed to calculate Clot Time/INR value'
        
        HCT_LUT_params_normal = self._get_HCT_calibration_values()
        
        self.logging.info('HCT LUT: {}'.format(HCT_LUT_params_normal))
        
        self.delete_file(LOT_FILE_ONE)
        
        # Copy the appropriate Lot file from those available.
        assert self.overwrite_and_program_new_lot_file(lct_file_path= HCT_CHANGED_LUT), 'Error programming new tag.'
       
        self.logging.info('Testing: Using 2:3 ratio HCT LUT')
        
        # Step 2 - Running INR sequence with a modified lot calibration file (2:3 ratio HCT LUT)
        # Valid INR result is expected.
        self.inr_setup_no_patient_no_login()
        
        verdict = self.run_inr_sequence_with_ohct(
            DIGIPOT_VALUES, LOWER_INR_TIMES, WHOLE_BLOOD_FILTER)
        
        assert verdict, 'INR failed to generate result'
        
        self.complete_to_end()
            
        result = self.verify_calculations(clotTime_only = False)
        assert result, 'Failed to calculate Clot Time/INR value'
        
        HCT_LUT_params_changed = self._get_HCT_calibration_values()
        
        self.logging.info('Modified HCT LUT: {}'.format(HCT_LUT_params_changed))
        
        assert self._compare_calibration_values(HCT_LUT_params_normal, HCT_LUT_params_changed),\
            'ERROR: Same LOT File used for both tests'
        
        self.logging.info(
            '*** Test Complete: Verify HCT value calibrated using LOT cal file LUT for HCT assay.')
        
        
    def test_INR_assay_no_HCT_LUT(self):
        
        '''INR Simulated System Test, Verifying Clot Time calculations
            This test steps through the INR process to the point of getting 
            a result on screen and verifies if the calculations of the clot time and INR are correct

            The Test requires an instrumented device and strip.

            The strip detect sample detect and fluid detect points are controlled
            via the Pi breakout, the Strip used has a scanned image of the strip
            for edge detect and a barcode for the read.

            The UI is driven via the console touch command.

            This test could be read as::
                When a LOT file with empty HCT LUT is sent to the
                instrument then the instrument displays an error 
                when it tries to apply the empty INR LUT
                to calibrate the INR value and aborts the test.
        '''
        
        # Copy the appropriate Lot file from those available.
        assert self.overwrite_and_program_new_lot_file(lct_file_path= HCT_NO_LUT), 'Error programming new tag.'
        self.power_on_uut()
        
        self.logging.info(
            '*** Test Start: Verify HCT value calibrated using LOT cal file LUT for HCT assay.')

        self.logging.info('Testing: Using an empty HCT LUT')
        
        # Step 3 - Running INR sequence with a modified lot calibration file (NO HCT LUT)
        # ERROR message is expected.
        self.inr_setup_no_patient()
        
        verdict = self.run_inr_sequence_with_ohct(
            DIGIPOT_VALUES, LOWER_INR_TIMES, WHOLE_BLOOD_FILTER)
        
        assert not verdict, 'INR generated a result'
        
        self.wait_for_serial_output(ERROR_NO_LUT_TABLE)
        
        self.clear_error_and_complete_to_end()
        
        self.logging.info(
            '*** Test Complete:  Verify HCT value calibrated using LOT cal file LUT for HCT assay.')
