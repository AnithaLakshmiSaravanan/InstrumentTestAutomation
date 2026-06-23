"""
Test for NT-proBNP assay high absolute error threshold.

This test verifies that the instrument displays an error when the high sensitivity
average exceeds the maximum absolute difference from one of the assays used to form the average.

Reference: S-RD-DOUT-00713 NT-proBNP Assay Procedure Specification
"""
from __future__ import absolute_import
from framework.assay_general.constants import ERROR_CODE_MAX_DIFF_EXCEEDED, WHOLE_BLOOD_FILTER
from framework.immuno.base_test_NTproBNP import BaseTestNTproBNP
from framework.immuno.immuno_calculations import TestQOSCalculations

NT_PRO_BNP_THRESH_BLOCK_HIGH_ABSOLUTE_ERROR_RESULT_INDEX_4_FILE1 = (
    'ntprobnp_binaries/Master_NTproBNP_1000243_high_absolute_error_result_index_4.lct')


class TestNTproBNPThreshHighAbsoluteError(BaseTestNTproBNP):
    TQOSC = TestQOSCalculations()

    def NTproBNP_high_absolute_error_and_verify_error_code(self, lct_file_path, result_index_list):
        """
        Validate high absolute error threshold in NT-proBNP assay.

        This test simulates the NT-proBNP process, ensuring the instrument throws
        an error if the high sensitivity average exceeds the maximum absolute difference.

        Args:
            lct_file_path (str): Path to the lot calibration file.
            result_index_list (list): List of result indices for validation.
            
        Raises:
            AssertionError: If the error is not detected or the test result is not marked as invalid.
        """

        assert self.overwrite_and_program_new_lot_file(lct_file_path=lct_file_path), 'Error programming new tag.'

        self.NTproBNP_setup_with_patient_details(sample='Capillary', ohct_filter=WHOLE_BLOOD_FILTER)

        verdict = self.run_NTproBNP_sequence(result_invalid=True)

        maximum_diff_error = self.catch_thresh_maximum_difference_exceeded_error()

        self.complete_to_end()

        assert verdict, 'FAIL: NT-proBNP failed to generate a result - Check if QOS is negative.'

        assert maximum_diff_error, 'FAIL: Failed to generate Maximum difference exceeded error.'

        for i in result_index_list:
            error_code_in_result = self.get_error_code_from_tr(block_number=i - 1)
            assert (
                    error_code_in_result == ERROR_CODE_MAX_DIFF_EXCEEDED), ('FAIL: Error code not generated - Test '
                                                                            'should have Error.')

    def test_NTproBNP_thresh_block_high_absolute_error_result_index_4(self):
        """
        Execute high absolute error threshold test using result index 4.

        This test ensures the instrument correctly identifies and reports a high
        absolute error when using the specified result index.
        """

        self.logging.info(
            '*** Test Start: NT-proBNP simulated system test - High Sensitivity Assay Absolute Error Result Index 4.')

        self.NTproBNP_high_absolute_error_and_verify_error_code(
            lct_file_path=NT_PRO_BNP_THRESH_BLOCK_HIGH_ABSOLUTE_ERROR_RESULT_INDEX_4_FILE1,
            result_index_list=[4])

        self.logging.info(
            '*** Test Complete: NT-proBNP simulated system test - High Sensitivity Assay Absolute Error Result Index 4.')
