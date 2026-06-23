"""
This test verifies that the NT-proBNP assay correctly processes capillary
samples and returns accurate results when the range absolute threshold is applied.

Reference: S-RD-DOUT-00713 NT-proBNP Assay Procedure Specification
"""

from __future__ import absolute_import
from framework.assay_general.constants import WHOLE_BLOOD_FILTER
from framework.immuno.base_test_NTproBNP import BaseTestNTproBNP
from framework.immuno.immuno_calculations import TestQOSCalculations

NT_PRO_BNP_BLOCK_RANGE_ABSOLUTE_RESULT_INDEX_4_FILE1 = (
    'ntprobnp_binaries/Master_NTproBNP_1000243_range_absolute_result_index_4.lct')


class TestNTproBNPThreshRangeAbsolute(BaseTestNTproBNP):
    TQOSC = TestQOSCalculations()

    def NTproBNP_range_absolute(self, lct_file_path, result_index):

        """
        Validate range absolute threshold logic in NT-proBNP assay.

        This test ensures that the system correctly processes the assay and
        applies the range absolute threshold to determine the final result.

        Args:
            lct_file_path (str): Path to the lot calibration file
            result_index (int): Index for the threshold block validation
        
        Raises:
            AssertionError: If the result is not generated or validated correctly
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

        result, final_result_chosen = self.verify_thresh_with_percent_check_block_range_absolute_result(
            lot_file_thresh_block_vals=lot_file_quant_thresh_block,
            range_optical_signals=range_optical_signals,
            high_assay_result=high_assay_result,
            range_assay_result=range_assay_result,
            sense_switch=2)

        assert result, 'FAIL: Did not choose Range Sensitivity Assay Absolute.'

        assert self.verify_final_test_result(final_result_chosen, final_result), 'FAIL:Wrong final result chosen'

    def test_NTproBNP_range_absolute_result_index_4(self):
        """
        Execute range absolute threshold test using result index 4
        """
        self.logging.info('*** Test Start: NT-proBNP simulated system test - Range Assay Absolute Result Index 4.')

        self.NTproBNP_range_absolute(lct_file_path=NT_PRO_BNP_BLOCK_RANGE_ABSOLUTE_RESULT_INDEX_4_FILE1,
                                     result_index=4)

        self.logging.info(
            '*** Test Complete: NT-proBNP serology simulated system test - Test Range Assay Absolute Result Index 4.')
