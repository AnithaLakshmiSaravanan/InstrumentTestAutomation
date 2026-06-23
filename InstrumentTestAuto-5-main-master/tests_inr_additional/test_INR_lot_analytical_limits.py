"""
Created on 29 Mar 2019

Testing analytical limits fetched from the LOT file
and implemented

The lot file has been modified under Parametric information > Quantitative Result Parameters
for Result Index 2 (INR assay) to Min and Max Analytical units 50 and 50.

@author: TP/DH
"""
import inspect
from framework.assay_general.TR_List import TestResultList
from framework.assay_general.TR_File import TestResultFile
from framework.assay_general.constants import WHOLE_BLOOD_FILTER
from framework.inr.base_test_inr import BaseTestInr
from framework.inr.inr_constants import DIGIPOT_VALUES, LOWER_INR_TIMES_INSIDE_PERMITTED_LIMITS, INR_HEADER_FILE


# File names of lot and script files.
MIN_MAX_0 = "inr_binaries/assay_processing_lcfs/Master_INR_1000243_MIN_MAX_0.lct"
MIN_MAX_50 = "inr_binaries/assay_processing_lcfs/Master_INR_1000243_MIN_MAX_50.lct"


class TestInrLotAnalyticalLimits(BaseTestInr):
    """Test to verify analytical limits are fetched from the lot cal file and implemented
    POC-4530

    Details of Lot file format are given in doc: 8256 0535

    Lot files can be modified with the Lot File Generator Program: LotFileGenerator
    Within the program load a generic lot file with sensible defaults and modify the following value to create test
    cases:
    Parametric Information > Test Identification Parameters > Maximum Ambient Temperature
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

        super(TestInrLotAnalyticalLimits, self).setup_class(nfc_tag='', nfc_fail_hard=False)
        super(TestInrLotAnalyticalLimits, self).setup()

            

    def teardown(self):
        """ Delete lot files from instrument.
        """
        super(TestInrLotAnalyticalLimits, self).teardown_class()
        
        
    def _verify_quantitative_standard_value_text(self):
        ''' Verify that the quantitative standard value text from the test result
        block 2 is >0 or <15 - this is what is printed on the screen.
        '''
        
        tr_list = TestResultList().get_list_of_results()
        tr_list.sort(reverse=True)
        test_result_set = tr_list[0]

        tr_file = TestResultFile(test_result_set)
        
        quant_result_text = tr_file.result_x_quantitative_standard_value_text(block_number = 1)
        
        self.logging.info('QuantitativeStandardValueText: {}'.format(quant_result_text))
        
        return quant_result_text
        

    def test_INR_assay_clot_time_outside_limits(self):
        '''
        This test steps through the INR process to the point of
        getting a result on screen and verifies if the 
        clot time is outside the indicated limits that
        the result is not displayed on the screen, but
        if the clot time is within the limits then
        the result is displayed on the screen.

        The Test requires an instrumented device and strip.

        The strip detect sample detect and fluid detect points are controlled
        via the Pi breakout, the Strip used has a scanned image of the strip
        for edge detect and a barcode for the read.

        The UI is driven via the console touch command.

        This test could be read as::
            After running a successful INR sequence
            with a normal LOT file with valid limits,
            the instrument displays a valid INR result
            on screen.

        .. note:: This test does not validate the actual result it merely
                  registers that a result was returned.

        '''  
        
        self.logging.info(
            '*** Test Start: Verify analytical limits are fetched from the lot file and implemented.')
        
        self.inr_setup_no_patient()
        
        verdict = self.run_inr_sequence_with_ohct(
            DIGIPOT_VALUES, LOWER_INR_TIMES_INSIDE_PERMITTED_LIMITS, WHOLE_BLOOD_FILTER)
        
        assert verdict, 'INR failed to generate result'
        
        self.complete_to_end()
        
        self.logging.info(
            '*** Test Complete:  Verify analytical limits are fetched from the lot file and implemented.')
        
        
    def test_INR_assay_clot_time_outside_limits_min_max_0(self):
        '''
        This test steps through the INR process to the point of 
        getting a result on screen and verifies if the 
        clot time is outside the indicated limits that
        the result is not displayed on the screen, but
        if the clot time is within the limits then
        the result is displayed on the screen.

        The Test requires an instrumented device and strip.

        The strip detect sample detect and fluid detect points are controlled
        via the Pi breakout, the Strip used has a scanned image of the strip
        for edge detect and a barcode for the read.

        The UI is driven via the console touch command.

        This test could be read as::
            After running a successful INR sequence
            with a LOT file with CT analytical limits 
            min = 0 = max, then the instrument
            will not display a valid INR result on screen
            but indicate that INR > 0.0
        
        .. note:: This test does not validate the actual result it merely
                  registers that a result was returned.

        '''
        assert self.overwrite_and_program_new_lot_file(lct_file_path=MIN_MAX_0
                                                       ), 'Error programming new tag.'
        self.logging.info(
            '*** Test Start: Verify analytical limits are fetched from the lot file (MIN = MAX = 0) and implemented.')
        
        self.inr_setup_no_patient()
        
        verdict = self.run_inr_sequence_with_ohct(
            DIGIPOT_VALUES, LOWER_INR_TIMES_INSIDE_PERMITTED_LIMITS, WHOLE_BLOOD_FILTER)
        
        assert verdict, 'INR failed to generate result'
        
        self.complete_to_end()
        
        quant_standard_value_text = self._verify_quantitative_standard_value_text()
        
        assert (quant_standard_value_text == ">0.0"), "ERROR: INR is within analytical limits"
        
        self.logging.info(
            '*** Test Complete:  Verify analytical limits are fetched from the lot file (MIN = MAX = 0) and implemented.')
        
   
    def test_INR_assay_clot_time_outside_limits_min_max_50(self):
        '''
        This test steps through the INR process to the point of
        getting a result on screen and verifies if the 
        clot time is outside the indicated limits that
        the result is not displayed on the screen, but
        if the clot time is within the limits then
        the result is displayed on the screen.

        The Test requires an instrumented device and strip.

        The strip detect sample detect and fluid detect points are controlled
        via the Pi breakout, the Strip used has a scanned image of the strip
        for edge detect and a barcode for the read.

        The UI is driven via the console touch command.

        This test could be read as::
            After running a successful INR sequence
            with a LOT file with CT analytical limits 
            min = 50 = max, then the instrument
            will not display a valid INR result on screen
            but indicate that INR < 50.0
        
        .. note:: This test does not validate the actual result it merely
                  registers that a result was returned.

        '''
        assert self.overwrite_and_program_new_lot_file(lct_file_path=MIN_MAX_50
                                                       ), 'Error programming new tag.'
        self.logging.info(
            '*** Test Start: Verify analytical limits are fetched from the lot file (MIN = MAX = 50) and implemented.')
        
        self.inr_setup_no_patient()
        
        verdict = self.run_inr_sequence_with_ohct(
            DIGIPOT_VALUES, LOWER_INR_TIMES_INSIDE_PERMITTED_LIMITS, WHOLE_BLOOD_FILTER)
        
        assert verdict, 'INR failed to generate result'
        
        self.complete_to_end()
        
        quant_standard_value_text = self._verify_quantitative_standard_value_text()
        
        assert (quant_standard_value_text == "<50.0"), "ERROR: INR is within analytical limits"
        
        self.logging.info(
            '*** Test Complete:  Verify analytical limits are fetched from the lot file (MIN = MAX = 50) and implemented.')
