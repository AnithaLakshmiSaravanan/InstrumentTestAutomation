"""
Testing HCT compensation parameters block fetched
from the LOT file and implemented
Created on 29 Mar 2019
@author: TP/DH
"""


from __future__ import absolute_import
from framework.assay_general.Audit_Log_Mes_File import AuditLogFile
from framework.inr.calculations import BaseTestCalculations
from framework.assay_general.constants import LOT_FILE_ONE, AUDITLOG, WHOLE_BLOOD_FILTER
from framework.inr.inr_constants import DIGIPOT_VALUES, LOWER_INR_TIMES, INR_HEADER_FILE

# Serial debug port timeout, in seconds.
SERIAL_TIMEOUT_SEC = 60

# Bin file names of lot files.
HCT_COMP_MOD = 'inr_binaries/assay_processing_lcfs/Master_INR_1000243_HCT_comp_mod.lct'


class TestHctCompensationParams(BaseTestCalculations):
    """Test to verify HCT compensation is correctly calculated and applied
    POC-4586

    Details of Lot file format are given in doc:
    8256 0535

    Lot files can be modified with the Lot File Generator Program: LotCalGenerator
    Within the program load a generic lot file with sensible defaults and modify the following value to create test
    cases:
    Parametric Information > Assay HCT Compensation Parameters > Threshold 1, Threshold 2, Low, Mid and High Compensation Slope
    Note that the Lot file needs to be correctly signed and must use the correct number to correspond to the strip.
    For instance if the strip number is 1000243203224 the lot file should be 1000243.
    Also the sequence of applying a lot file from the NFC tag is different from manually uploading the Lot file. In
    particular, when a Lot file is read from an NFC tag a SHA-256 hash is computed automatically and appended. This hash
    is missing from the manually uploaded file so must be added manually. Further details can be found in doc:
    8256 1123a Lot File Encryption and Authentication Design Description.docx
    """

        
    def _get_HCT_comp_values(self):
        """ Parse the auditlog file and return HCT compensation parameters.
            Step 2, 3 and 8
        
        """
        # Get the last audit file from the logfiles dir and extract the result information from it
        # Get the latest .MES file from the logfiles directory
        HCT_comp_params = []
        
        MES_file_name = self.get_highest_MES_file_name()

        if MES_file_name > 0:
            calc_status = True    
        else:
            self.logging.error('.MES file name not found FAIL')
            calc_status = False

        if calc_status:
            FS = AuditLogFile(AUDITLOG, MES_file_name)
            
            threshold_low = FS.get_float('Threshold 1  (low)')
            threshold_high = FS.get_float('Threshold 2  (high)')
            compensation_slope_low = FS.get_float('CompensationRegionSlope (low)')
            compensation_slope_mid = FS.get_float('CompensationRegionSlope (mid)')
            compensation_slope_high = FS.get_float('CompensationRegionSlope (high)')
            
            HCT_comp_params = [threshold_low, threshold_high, compensation_slope_low, compensation_slope_mid, compensation_slope_high]
        
        return HCT_comp_params
    
    
    def _compare_HCT_params(self, HCT_params_normal, HCT_params_changed):
        params_changed = False
        
        if HCT_params_normal != HCT_params_changed:
            params_changed = True
        
        return params_changed
        
    
    def test_INR_assay_HCT_params(self):
        '''INR Simulated System Test, Verifying Clot Time calculations
        This test steps through the INR process to the point of getting 
        a result on screen and verifies if the calculations of the clot time and INR are correct
        This depends on the information given in the LOT file

        The Test requires an instrumented device and strip.

        The strip detect sample detect and fluid detect points are controlled
        via the Pi breakout, the Strip used has a scanned image of the strip
        for edge detect and a barcode for the read.

        The UI is driven via the console touch command.

        This test could be read as::

            Given that there is a normal LOT file present
            The instrument runs a normal INR sequence and
            the instrument uses the HCT compensation params
            To get a valid INR result.
            
            The HCT value measured lies under T1.
            
            The results from the UUT match the values
            calculated using the spectra data from the buffer.
            
            LOT file with changed HCT compensation params
            is sent to the UUT with appropriate lot script.
            The instrument runs a normal INR sequence and
            the uses the changed HCT compensation params
            to get a valid INR result.
            
            The HCT value measured lies between T1 and T2.
            
            The test passes if the tests use different
            LOT files, that is, the HCT compensation params
            values have been changed between tests.

        .. note:: This test does not validate the actual result it merely
                  registers that a result was returned.

        '''
        
        self.logging.info(
            '*** Test Start: Verify HCT compensation parameters block is correctly read from a LOT file and applied.')
        
        self.logging.info('Testing: HCT measured value lies under Threshold 1.')
        
        # Running INR sequence using normal LOT file
        self.inr_setup_no_patient()
        
        verdict = self.run_inr_sequence_with_ohct(
            DIGIPOT_VALUES, LOWER_INR_TIMES, WHOLE_BLOOD_FILTER)
        
        assert verdict, 'INR failed to generate result'
        
        self.complete_to_end()
        
        # Step 9 - 17
        result = self.verify_calculations(clotTime_only = False)
        assert result, 'Failed to calculate Clot Time/INR value'
        
        HCT_COMP_PARAMS_NORMAL = self._get_HCT_comp_values()
        
        self.logging.info('HCT compensation params: {}'.format(HCT_COMP_PARAMS_NORMAL))
        
        self.sleep(5)
        
        self.delete_file(LOT_FILE_ONE)
        
        # Lot file with changed compensation parameters - steps 31 - 42
        # Send LOT file with changed HCT calculation parameters to the instrument.
        assert self.overwrite_and_program_new_lot_file(lct_file_path= HCT_COMP_MOD), 'Error programming new tag.'
        
        self.logging.info('Testing: HCT measured value lies between Threshold 1 and Threshold 2.')
        
        self.inr_setup_no_patient_no_login()
        
        verdict = self.run_inr_sequence_with_ohct(
            DIGIPOT_VALUES, LOWER_INR_TIMES, WHOLE_BLOOD_FILTER)
        
        assert verdict, 'INR failed to generate result'
        
        self.complete_to_end()
        
        # Steps 52 - 60
        result = self.verify_calculations(clotTime_only = False)
        assert result, 'Failed to calculate Clot Time/INR value'
        
        HCT_COMP_PARAMS_CHANGED = self._get_HCT_comp_values()
        
        self.logging.info('HCT compensation params: {}'.format(HCT_COMP_PARAMS_CHANGED))
        
        # Step 61
        assert self._compare_HCT_params(HCT_COMP_PARAMS_NORMAL, HCT_COMP_PARAMS_CHANGED), 'ERROR: Same LOT File used for both tests'
        
        self.logging.info(
            '*** Test Complete: Verify HCT compensation parameters block is correctly read from a LOT file and applied.')

