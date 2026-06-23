"""
Testing HCT calculation parameters block fetched
from the LOT file and implemented

Verifying INRP 114, INRP 012

Ref: S-RD-DOUT-00080

Created on 29 Mar 2019
@author: TP/DH
"""

from __future__ import absolute_import
from framework.inr.calculations import BaseTestCalculations
from framework.assay_general.Audit_Log_Mes_File import AuditLogFile
from framework.assay_general.Lot_File import LotFileFromDevice
from framework.assay_general.constants import WHOLE_BLOOD_FILTER, LOT_FILE_ONE, LOT_FILE, AUDITLOG
from framework.inr.inr_constants import DIGIPOT_VALUES, LOWER_INR_TIMES, INR_HEADER_FILE

# Bin file names of lot files.
HCT_CALC_MOD = 'inr_binaries/assay_processing_lcfs/Master_INR_1000243_HCT_calc_mod.lct'


class TestInrLotHctCalculationParamterBlock(BaseTestCalculations):
    """Test to verify lot HCT calculation parameter block is correctly read and applied
    POC-4541

    Details of Lot file format are given in doc:
    8256 0535

    Lot files can be modified with the Lot File Generator Program: LotCalGenerator
    Within the program load a generic lot file with sensible defaults and modify the following value to create test
    cases:
    Parametric Information > HCT Assay Calculation Parameters > Plasma Maximum Threshold Value, Blood Threshold Value and Blood Maximum Value.
    Note that the Lot file needs to be correctly signed and must use the correct number to correspond to the strip.
    For instance if the strip number is 1000243203224 the lot file should be 1000243.
    Also the sequence of applying a lot file from the NFC tag is different from manually uploading the Lot file. In
    particular, when a Lot file is read from an NFC tag a SHA-256 hash is computed automatically and appended. This hash
    is missing from the manually uploaded file so must be added manually. Further details can be found in:
    8256 1123a Lot File Encryption and Authentication Design Description.docx
    """
    
        
    def _get_HCT_calc_values_and_assay_results(self):
        """ Parse the Auditlog file and return the HCT calculations parameters.
        
        """
        # Get the last audit file from the logfiles dir and extract the result information from it
        # Get the latest .MES file from the logfiles directory
        HCT_calc_params = {}
        
        MES_file_name = self.get_highest_MES_file_name()
        
        try:
            if MES_file_name > 0:
                FS = AuditLogFile(AUDITLOG, MES_file_name)
            
                max_threshold = FS.get_float('Max Blood Threshold')
                blood_threshold = FS.get_float('Whole Blood Threshold')
                plasma_threshold = FS.get_float('Plasma Threshold')
                
                HCT_value = FS.hct_percent_value()
                
                assay_error_message = FS.get_string('AssayNumber  1 :')
                assay_error_message = assay_error_message.split(',')[0]
            
                HCT_calc_params = {"plasmaMaxThreshValue": max_threshold,
                                   "bloodThreshValue": blood_threshold,
                                   "bloodMaxValue": plasma_threshold}
                assert (len(HCT_calc_params) != 0)
                
        except AssertionError:
            self.logging.error('.MES file not found or HCT calculations values could not be extracted.')
     
        return HCT_calc_params, HCT_value, assay_error_message
    

    def _get_HCT_calc_values_for_lot_file(self):
        """Open lot file and read out parameters.
        """
        lf = LotFileFromDevice()
        lf.read_lot_file(wrapped_command="file lfopen {}".format(LOT_FILE))
        hct_calc_params = lf.hct_calculation_params

        return hct_calc_params
    

    def _are_HCT_params_equal(self, HCT_params_normal, HCT_params_changed):
        ''' Verify that the calculation parameters used for the first test
        are not the same as the calculation parameters used for the seconds test.
        '''
        params_changed = False
        
        if HCT_params_normal != HCT_params_changed:
            params_changed = True
        
        return params_changed


    def test_INR_assay_HCT_calc_params(self):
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
            the instrument uses the HCT calculation params
            To get a valid INR result.
            
            HCT measured value lies between MIN and MAX
            blood threshold parameters -> correct sample.
            
            The normal LOT file is deleted and a LOT file
            with changed HCT calculation params is sent 
            to the UUT and the same test is performed again.
            The instrument runs an INR sequence w. HCT OOR
            and the instrument uses the HCT calculations 
            params to get an Invalid Sample error message.
            
            HCT measured value lies under MIN blood 
            threshold parameters -> invalid sample.
            
            The test passes if the tests use different
            LOT files, that is, the HCT calculations parameters
            values have been changed between tests.
            
        .. note:: This test does not validate the actual result it merely
                  registers that a result was returned.

        '''
                 
        self.logging.info(
            '*** Test Start: Verify HCT calculation parameters block is correctly read from a LOT file and applied.')
        
        self.logging.info('Testing: HCT measured value lies between MIN and MAX blood threshold parameters.')
       
        # Step 1 - Run INR sequence with normal LOT file
        self.inr_setup_no_patient()
        
        verdict = self.run_inr_sequence_with_ohct(
            DIGIPOT_VALUES, LOWER_INR_TIMES, WHOLE_BLOOD_FILTER)
        
        assert verdict, 'INR failed to generate result'
        
        self.complete_to_end()

        # Steps 2 - 5 - Read HCT parameters from lot file.
        hct_calc_params = self._get_HCT_calc_values_for_lot_file()
        self.logging.info('HCT calculation params from lot file: {}'.format(hct_calc_params))

        # Step 6 - 7 - Read HCT calculation parameters
        HCT_calc_params_normal, _, _ = self._get_HCT_calc_values_and_assay_results()
        
        self.logging.info('HCT calculation params from result: {}'.format(HCT_calc_params_normal))

        # Step 8.
        expected_parameters = {"plasmaMaxThreshValue": 5.0, "bloodThreshValue": 25.0, "bloodMaxValue": 55.0}
        assert expected_parameters == hct_calc_params,\
            'ERROR: Unexpected HCT calculation parameters given in LOT File: expected: {} actual: {}'.\
            format(expected_parameters, hct_calc_params)
        assert self._are_HCT_params_equal(hct_calc_params, HCT_calc_params_normal),\
            'ERROR: HCT calculation parameters used do not match those given in LOT File'

        self.delete_file(LOT_FILE_ONE)
        
        # Send LOT file with changed HCT calculation parameters to the instrument.
        assert self.overwrite_and_program_new_lot_file(lct_file_path=HCT_CALC_MOD), 'Error programming new tag.'

        self.logging.info('Testing: HCT measured value lies below the MIN blood threshold parameter.')
        
        # Step 10 - Run INR sequence with changed calculation parameters
        # HCT lies under the HCT calculation parameters for blood
        self.inr_setup_no_patient_no_login()
            
        verdict = self.run_inr_sequence_with_ohct(
            DIGIPOT_VALUES, LOWER_INR_TIMES, WHOLE_BLOOD_FILTER)
        
        assert not verdict, 'INR generated a result'
        
        # Step 12 - 14 - Catch and clear HCT error message - Error 019
        self.catch_and_clear_hematocrit_out_of_range_error()
        
        self.complete_to_end()

        # Steps 15 - 16 - Read HCT parameters from lot file.
        hct_calc_params = self._get_HCT_calc_values_for_lot_file()
        self.logging.info('HCT calculation params from lot file: {}'.format(hct_calc_params))

        # Step 17 - 18 - Verify HCT calculation parameters have been changed.
        HCT_calc_params_changed, HCT_value, assay_result_message = self._get_HCT_calc_values_and_assay_results()
        
        self.logging.info('HCT calculation params: {}'.format(HCT_calc_params_changed))

        # Step 19.
        expected_parameters = {"plasmaMaxThreshValue": 10.0, "bloodThreshValue": 50.0, "bloodMaxValue": 60.0}
        assert expected_parameters == hct_calc_params,\
            'ERROR: Unexpected HCT calculation parameters given in LOT File: expected: {} actual: {}'.\
                format(expected_parameters, hct_calc_params)
        assert self._are_HCT_params_equal(hct_calc_params, HCT_calc_params_changed),\
            'ERROR: HCT calculation parameters used do not match those given in LOT File'

        assert self._are_HCT_params_equal(HCT_calc_params_normal, HCT_calc_params_changed),\
            'ERROR: Same LOT File used for both tests'
         
        # Step 20 - Verify HCT value.
        assert HCT_value < expected_parameters["bloodThreshValue"], 'ERROR: HCT value is not under blood threshold value.'
        
        # Step 21 - Verify assay error message.
        assert assay_result_message == 'ERROR_OPTICAL_HCT_INVALID_SAMPLE_APPLIED', 'ERROR: Error message not found in auditlog file.'
        
        self.logging.info(
            '*** Test Complete: Verify HCT calculation parameters block is correctly read from a LOT file and applied.')
