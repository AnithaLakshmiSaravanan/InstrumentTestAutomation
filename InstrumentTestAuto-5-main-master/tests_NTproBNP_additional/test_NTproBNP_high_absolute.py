"""
System test for NT-proBNP assay high absolute threshold validation.

Validates that the system correctly processes capillary samples and returns
accurate high sensitivity results when the high absolute threshold is applied.

Reference: NT-proBNP Assay Procedure Specification (S-RD-DOUT-00713)
"""

from __future__ import absolute_import
from framework.assay_general.constants import WHOLE_BLOOD_FILTER
from framework.immuno.base_test_NTproBNP import BaseTestNTproBNP
from framework.immuno.immuno_calculations import TestQOSCalculations

NT_PRO_BNP_THRESH_BLOCK_HIGH_ABSOLUTE_RESULT_INDEX_4_FILE1 = (
    'ntprobnp_binaries/Master_NTproBNP_1000243_high_absolute_result_index_4.lct')


class TestNTproBNPHighAbsolute(BaseTestNTproBNP):
    TQOSC = TestQOSCalculations()

    def NTproBNP_high_absolute(self, lct_file_path, result_index):
        """
        Execute NT-proBNP system test for high absolute threshold scenario.
           
        Validates that high sensitivity results are correctly calculated and 
        the appropriate threshold is applied for high absolute cases.
        
        Test flow:
        1. Programs device with specified lot calibration file
        2. Sets up test with capillary sample parameters
        3. Executes NT-proBNP measurement sequence
        4. Validates optical signals and calibration
        5. Verifies high sensitivity result calculation
        6. Confirms correct threshold application
    
        Args:
            lct_file_path (str): Path to lot calibration file
            result_index (int): Index for threshold block validation
        
        Raises:
            AssertionError: If lot programming fails, result generation fails, 
            or final result validation fails
        """
 
    
        # Copy the appropriate Lot file from those available.
        assert self.overwrite_and_program_new_lot_file(lct_file_path=lct_file_path), 'Error programming new tag.'

        self.NTproBNP_setup_with_patient_details(sample='Capillary', ohct_filter=WHOLE_BLOOD_FILTER)
 
        verdict = self.run_NTproBNP_sequence()

        self.complete_to_end()

        assert verdict, 'NT-proBNP failed to generate result - Check if QOS is negative.'

        calibrated_values = self.get_calibrated_NTproBNP_assay_values()

        range_assay_result = range_optical_signals = calibrated_values[2]

        self.logging.info('Optical signals used in Range Assay Average: {}'.format(range_optical_signals))

        high_assay_result, high_calibrated_signals = self.calculate_average_of_high_signals(calibrated_values)

        self.logging.info('Optical signals used in High Sensitivity Assay Average: {}'.format(high_calibrated_signals))

        lot_file_quant_thresh_block = self.get_quant_result_thresh_with_percent_check_block_values_from_lotfile(
            result_index_number=result_index)

        final_result = self.get_final_result_from_tr(block_number=result_index - 1)

        self.logging.info(final_result)

        result, final_result_chosen = self.verify_thresh_with_percent_check_block_high_absolute_result(
            lot_file_thresh_block_vals=lot_file_quant_thresh_block,
            high_optical_signals=high_calibrated_signals,
            high_assay_result=high_assay_result,
            range_assay_result=range_assay_result,
            sense_switch=2)

        assert result, 'FAIL: Did not choose High Sensitivity Assay Absolute.'

        assert self.verify_final_test_result(final_result_chosen, final_result), 'FAIL: Wrong final result chosen'

    def test_NTproBNP_high_absolute_result_index_4(self):
        self.logging.info(
            '*** Test Start: NT-proBNP simulated system test - High Sensitivity Assay Absolute - result index 4.')

        self.NTproBNP_high_absolute(lct_file_path=NT_PRO_BNP_THRESH_BLOCK_HIGH_ABSOLUTE_RESULT_INDEX_4_FILE1,
                                    result_index=4)

        self.logging.info(
            '*** Test Complete: NT-proBNP simulated system test - High Sensitivity Assay Absolute - result index 4.')
