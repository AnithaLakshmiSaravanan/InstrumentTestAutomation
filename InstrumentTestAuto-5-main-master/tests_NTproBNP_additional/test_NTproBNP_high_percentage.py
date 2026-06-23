"""
System test for NT-proBNP assay high percentage threshold validation.

Validates that the system correctly selects the high sensitivity assay result
when the range assay average is less than the range threshold parameter, or
when the maximum difference between range assay values is exceeded.

Reference: S-RD-DOUT-00713 NT-proBNP Assay Processing Specification
"""

from __future__ import absolute_import
from framework.assay_general.constants import WHOLE_BLOOD_FILTER
from framework.immuno.base_test_NTproBNP import BaseTestNTproBNP

NT_PRO_BNP_THRESH_BLOCK_HIGH_PERCENTAGE_RESULT_INDEX_4_FILE1 = (
    'ntprobnp_binaries/Master_NTproBNP_1000243_high_percentage_result_index_4.lct')


class TestNTproBNPHighSensitivityAssay(BaseTestNTproBNP):

    def NTproBNP_high_percentage(self, lct_file_path, result_index):
        """
        Execute NT-proBNP system test for high percentage threshold scenario.
    
        Validates that high sensitivity results are correctly selected when:
            1. Range assay average is below the range threshold parameter
            2. Maximum difference between range assay values is exceeded

        Args:
            lct_file_path (str): Path to lot calibration file
            result_index (int): Index for threshold block validation
        
        Raises:
            AssertionError: If high sensitivity result is not correctly chosen 
            or if final result validation fails
        """

        assert self.overwrite_and_program_new_lot_file(lct_file_path=lct_file_path), 'Error programming new tag.'

        self.NTproBNP_setup_with_patient_details(sample='Capillary', ohct_filter=WHOLE_BLOOD_FILTER)

        verdict = self.run_NTproBNP_sequence()

        self.complete_to_end()

        assert verdict, 'NT-proBNP failed to generate result - Check if QOS is negative.'

        calibrated_values = self.get_calibrated_NTproBNP_assay_values()

        self.logging.info('Calibrated Values {}'.format(calibrated_values))

        high_assay_result, high_calibrated_signals = self.calculate_average_of_high_signals(calibrated_values)

        self.logging.info('Optical signals used in High Sensitivity Assay Average: {}'.format(high_calibrated_signals))

        range_assay_result = range_optical_signals = calibrated_values[2]

        self.logging.info('Optical signals used in Range Assay Average: {}'.format(range_optical_signals))

        lot_file_quant_thresh_block = self.get_quant_result_thresh_with_percent_check_block_values_from_lotfile(
            result_index_number=result_index)

        final_result = self.get_final_result_from_tr(block_number=result_index - 1)

        result, final_result_chosen = self.verify_thresh_with_percent_check_block_high_percentage_result(
            lot_file_thresh_block_vals=lot_file_quant_thresh_block,
            high_optical_signals=high_calibrated_signals,
            high_assay_result=high_assay_result,
            range_assay_result=range_assay_result,
            sense_switch=2)

        assert result, 'FAIL: Did not choose High Sensitivity Assay Average as result.'

        assert self.verify_final_test_result(final_result_chosen, final_result), 'FAIL: Wrong final result chosen'

    def test_NTproBNP_high_percentage_result_index_4(self):
        """
        Test case using result index 4 for high percentage threshold validation.
        """
        self.logging.info('*** Test Start: NT-proBNP simulated system test - High Sensitivity Assay Result Index 4.')

        self.NTproBNP_high_percentage(lct_file_path=NT_PRO_BNP_THRESH_BLOCK_HIGH_PERCENTAGE_RESULT_INDEX_4_FILE1,
                                      result_index=4)

        self.logging.info('*** Test Complete: NT-proBNP simulated system test - High Sensitivity Assay Result Index 4.')
