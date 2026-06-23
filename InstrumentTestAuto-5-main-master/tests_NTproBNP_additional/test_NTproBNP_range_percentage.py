"""
Test for NT-proBNP assay range percentage threshold.

This test verifies that the NT-proBNP assay correctly processes samples and
applies the range percentage threshold to produce accurate results.

Reference: S-RD-DOUT-00713 NT-proBNP Assay Procedure Specification
"""

from __future__ import absolute_import
from framework.assay_general.constants import WHOLE_BLOOD_FILTER
from framework.immuno.base_test_NTproBNP import BaseTestNTproBNP

NT_PRO_BNP_THRESH_BLOCK_RANGE_RESULT_INDEX_4_FILE1 = (
    'ntprobnp_binaries/Master_NTproBNP_1000243_range_percentage_result_index_4.lct')


class TestNTproBNPRangePercentage(BaseTestNTproBNP):

    def NTproBNP_range_percentage(self, lct_file_path, result_index):
        """
        Validate the range percentage threshold in the NT-proBNP assay.
        
        Ensures the assay processes correctly and applies the range percentage 
        threshold to determine the final result.

        Args:
            lct_file_path (str): Path to the lot calibration file.
            result_index (int): Index for the threshold block validation.
        
        Raises:
            AssertionError: If the result is not generated or validated correctly.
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

        result, final_result_chosen = self.verify_thresh_with_percent_check_block_range_percentage_result(
            lot_file_thresh_block_vals=lot_file_quant_thresh_block,
            range_optical_signals=range_optical_signals,
            high_assay_result=high_assay_result,
            range_assay_result=range_assay_result,
            sense_switch=2)

        assert result, 'FAIL: Did not choose Range Assay Average as result.'

        assert self.verify_final_test_result(final_result_chosen, final_result), 'FAIL: Wrong final result chosen'

    def test_NTproBNP_range_percentage_result_index_4(self):
        """
        Perform the range percentage threshold test using result index 4.
        """
        self.logging.info('*** Test Start: NT-proBNP simulated system test - Range Assay Result Index 4.')

        self.NTproBNP_range_percentage(lct_file_path=NT_PRO_BNP_THRESH_BLOCK_RANGE_RESULT_INDEX_4_FILE1, result_index=4)

        self.logging.info('*** Test Complete: NT-proBNP simulated system test - Range Assay Result Index 4.')
