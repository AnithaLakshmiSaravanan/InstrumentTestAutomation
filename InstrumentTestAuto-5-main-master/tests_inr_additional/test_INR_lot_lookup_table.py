"""
Testing INR calibration LUT is fetched from 
the LOT file and implemented
Created on 29 Mar 2019

@author: TP/DH
"""

from __future__ import absolute_import
from framework.inr.calculations import BaseTestCalculations
from framework.assay_general.Audit_Log_Mes_File import AuditLogFile
from framework.assay_general.Lot_File import LotFileFromDevice
from framework.assay_general.constants import (LOT_FILE_ONE, LOT_FILE, AUDITLOG,
                                               WHOLE_BLOOD_FILTER, FINGER_STICK_BLOOD, DATA_TYPE_1,
                                               DATA_TYPE_2, ERROR_NO_LUT_TABLE)
from framework.inr.inr_constants import (DIGIPOT_VALUES,LOWER_INR_TIMES, INR_HEADER_FILE)

# File names of lot and script files.
INR_CHANGED_LUT = "inr_binaries/assay_processing_lcfs/Master_INR_1000243_INR_changed_LUT.lct"
INR_NO_LUT = "inr_binaries/assay_processing_lcfs/Master_INR_1000243_INR_LUT_zero.lct"

# Calibration curve parameters (20:1 ratio)
# Assay calibration table parameters are described in
# 8256 0535 Lot file Design Description
CONV_FACTOR = 33554.429688
X_0 = 0
X_1 = 10000
Y_0_INT = 0
Y_1_INT = 16777215


class TestInrLotLookupTable(BaseTestCalculations):
    """Test to verify INR value calibrated using LOT cal file look up table for INR assay
    POC-4542
    Steps 1 - 15.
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
        super(TestInrLotLookupTable, self).setup_class()
        super(TestInrLotLookupTable, self).setup()
            

    def teardown(self):
        """ Delete lot files from instrument.
        """
        super(TestInrLotLookupTable, self).teardown_class()
    
    
    def _get_INR_calibration_values(self):
        """ Parse the auditlog file and return the calibration parameters.
        
        """

        # Get the last audit file from the logfiles dir and extract the result information from it
        # Get the latest .MES file from the logfiles directory
        INR_calibration_values = []
        
        MES_file_name = self.get_highest_MES_file_name()
        
        try:
            if MES_file_name > 0:
                FS = AuditLogFile(AUDITLOG, MES_file_name)
            
                INR_calibration_values = FS.get_INR_LUT()
                assert (len(INR_calibration_values) != 0)
                
        except AssertionError:
            self.logging.error('.MES file not found or INR calibration values could not be extracted.')
        
        return INR_calibration_values
    
    
    def _get_information_from_lot_file(self):
        """Open lot file and read out parameters.
        """
        lf = LotFileFromDevice()
        lf.read_lot_file(wrapped_command="file lfopen {}".format(LOT_FILE))
        cal_curve = lf.get_assay_LUT(assay_nr = "2")
        sample_types = lf.sample_types
        data_types = lf.data_types

        return cal_curve, sample_types, data_types
    
    
    def _are_calibration_values_equal(self, cal_val_norm, cal_val_changed):
        """Check if the calibration values have been changed.
        """
        not_same = False
        
        if cal_val_norm[0] != cal_val_changed[0]:
            not_same = True
                
        return not_same
        
    
    def test_INR_assay_INR_LUT(self):
        '''INR Simulated System Test, Verifying Clot Time calculations
        This test steps through the INR process to the point of getting 
        a result on screen and verifies if the calculations of the clot time and INR are correct

        The Test requires an instrumented device and strip.

        The strip detect sample detect and fluid detect points are controlled
        via the Pi breakout, the Strip used has a scanned image of the strip
        for edge detect and a barcode for the read.

        The UI is driven via the console touch command.

        This test could be read as::
        
            After running a successful INR sequence
            The instrument uses the calibration curve LUT
            from the LOT file to get the INR Raw value
            The INR Raw value from UUT matches the
            INR Raw value calculated by the test.
            
            Current LOT file is deleted and a new INR
            test is started using a LOT file with 
            changed INR LUT.
            
            The instrument will use the changed values 
            from the new LOT file to get an INR Raw value 
            after running a successful INR sequence.
            The INR Raw value from UUT matches the
            INR Raw value calculated by the test.
            
            Lot file with calibration values 20:1.
            
            The test passes if the tests use different
            LOT files, that is, the INR LUT calibration
            values have been changed between tests.

        '''

        self.logging.info(
            '*** Test Start: Verify INR value calibrated using LOT cal file LUT for INR assay.')
        
        # Step 16 - Run INR sequence
        self.inr_setup_no_patient()
        
        verdict = self.run_inr_sequence_with_ohct(
            DIGIPOT_VALUES, LOWER_INR_TIMES, WHOLE_BLOOD_FILTER)
        
        assert verdict, 'INR failed to generate result'
        
        self.complete_to_end()
        
        # Steps 17 - 20
        _inr_LUT_params, _, _ = self._get_information_from_lot_file()
        
        # Step 21 - 25 - verifying INR calculations
        result = self.verify_calculations(clotTime_only = False)
        assert result, 'Failed to calculate Clot Time/INR value'
        
        # Step 26 - Note the Cal Curve Parameters
        inr_LUT_params_normal = self._get_INR_calibration_values()
        
        self.logging.info('INR LUT: {}'.format(inr_LUT_params_normal))
        
        self.delete_file(LOT_FILE_ONE)
        
        # Copy the appropriate Lot file from those available.
        self.logging.info("Programming new LOT file with modified INR LUT.")
        assert self.overwrite_and_program_new_lot_file(lct_file_path= INR_CHANGED_LUT), 'Error programming new tag.'

        # Step 27 in - Run INR sequence with modified LOT file (20:1 INR LUT ratio)
        self.inr_setup_no_patient_no_login()
        
        verdict = self.run_inr_sequence_with_ohct(
            DIGIPOT_VALUES, LOWER_INR_TIMES, WHOLE_BLOOD_FILTER)
        
        assert verdict, 'INR failed to generate result'
        
        self.complete_to_end()
        
        # Steps 28 - 30.
        inr_LUT_params, sample_types, data_types = self._get_information_from_lot_file() 
        
        # Step 31.
        assert data_types[0] == DATA_TYPE_1,'ERROR: OPT_HAEMATOCRIT is not data type for Assay 1'
        
        # Step 32.
        assert data_types[1] == DATA_TYPE_2, 'ERROR: TIME is not data type for Assay 2'
        
        # Step 33.
        assert sample_types[1] == FINGER_STICK_BLOOD, 'ERROR: FINGER_STICK_BLOOD is not a sample type'
        
        # Calibration curve paramameter from LOT file
        expected_parameters = [CONV_FACTOR, X_0, Y_0_INT, X_1, Y_1_INT]
        
        # Step 34.
        assert expected_parameters == inr_LUT_params,\
                'ERROR: Unexpected Cal Curve parameters given in LOT File: expected: {} actual: {}'.\
                format(expected_parameters, inr_LUT_params) 
        
        # Step 35 - 41 - Verify INR calculations.
        result = self.verify_calculations(clotTime_only = False)
        assert result, 'Failed to calculate Clot Time/INR value'
        
        # Step 38.
        inr_LUT_params_changed = self._get_INR_calibration_values()
        
        self.logging.info('Modified INR LUT: {}'.format(inr_LUT_params_changed))
        
        assert self._are_calibration_values_equal(inr_LUT_params_normal, inr_LUT_params_changed), 'ERROR: Same LOT File used for both tests'
        
        self.logging.info(
            '*** Test Complete: Verify INR value calibrated using LOT cal file LUT for INR assay.')
        

    def test_INR_assay_no_INR_LUT(self):
        '''INR Simulated System Test, Verifying Clot Time calculations
            This test steps through the INR process to the point of getting 
            a result on screen and verifies if the calculations of the clot time and INR are correct

            The Test requires an instrumented device and strip.

            The strip detect sample detect and fluid detect points are controlled
            via the Pi breakout, the Strip used has a scanned image of the strip
            for edge detect and a barcode for the read.

            The UI is driven via the console touch command.

            This test could be read as::
                When a LOT file with empty INR LUT is sent to the
                instrument then the instrument displays an error 
                when it tries to apply the empty INR LUT
                to calibrate the INR value and aborts the test.
        '''
        
        # Copy the appropriate Lot file from those available.
        assert self.overwrite_and_program_new_lot_file(lct_file_path= INR_NO_LUT), 'Error programming new tag.'
        self.power_on_uut()

        self.logging.info(
            '*** Test Start: Verify instrument reports an error when using an empty INR LUT for INR assay.')
        
        self.inr_setup_no_patient()
        
        verdict = self.run_inr_sequence_with_ohct(
            DIGIPOT_VALUES, LOWER_INR_TIMES, WHOLE_BLOOD_FILTER)
        
        assert not verdict, 'INR generated a result when none was expected.'
        
        self.wait_for_serial_output(ERROR_NO_LUT_TABLE)
        
        self.clear_error_and_complete_to_end()
        
        self.logging.info(
            '*** Test Complete:  Verify instrument reports an error when using an empty INR LUT for INR assay.')
