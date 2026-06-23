'''Test for CRP assay - Quantitative Logical Maximum Difference Error.

This test verifies that the instrument correctly handles cases where the maximum
difference between logical test blocks is exceeded, both for absolute and percentage
differences. It ensures proper error detection and handling behavior.

Key Features:
- Validates absolute difference error handling
- Validates percentage difference error handling
- Verifies error code generation and reporting
- Ensures proper test abortion behavior
'''

from __future__ import absolute_import
from framework.assay_general.constants import WHOLE_BLOOD_FILTER, ERROR_CODE_MAX_DIFF_EXCEEDED
from framework.immuno.base_test_crp import BaseTestCRP
from framework.immuno.immuno_constants import CRP_HEADER_FILE, ERROR_THRESHOLD_MAX_DIFF_EXCEEDED

CRP_QUANT_LOGICAL_ABSOLUTE_DIFF_ERROR = "crp_binaries/assay_processing_lcfs/Master_CRP_1000243_logical_test_block_absolute_diff_error.lct"
CRP_QUANT_LOGICAL_PERCENT_DIFF_ERROR = "crp_binaries/assay_processing_lcfs/Master_CRP_1000243_logical_test_block_percent_diff_error.lct"


class TestCRPQuantLogicalMaxDiffError(BaseTestCRP):


    @classmethod
    def setup_class(cls):
        """Initialize test class setup."""
        pass  # Performed as part of "test setup"

    @classmethod
    def teardown_class(cls):
        """Clean up test class resources."""
        pass  # Performed as part of "test teardown"

    def setup(self):
        """Initialize test setup for each test method."""
        super(TestCRPQuantLogicalMaxDiffError, self).setup_class(nfc_tag="")
        super(TestCRPQuantLogicalMaxDiffError, self).setup()

    def teardown(self):
        """Clean up resources after each test method."""
        super(TestCRPQuantLogicalMaxDiffError, self).teardown_class()

    def run_CRP_verify_max_diff_exceeded_error(self, file1):
        """Execute CRP test sequence with maximum difference error verification.

        This method runs the CRP test sequence with a specific lot file configuration
        that should trigger a maximum difference error, and verifies the error handling.

        Args:
            file1 (str): Path to the lot file that will trigger the error

        Expected Results:
            - System should detect maximum difference exceeded condition
            - Appropriate error code should be generated
            - Test should be aborted with correct error message
        """
        assert self.overwrite_and_program_new_lot_file(lct_file_path=file1), 'FAIL: Error programming new tag.'

        self.crp_setup_with_patient_details(sample='Capillary', ohct_filter=WHOLE_BLOOD_FILTER)

        verdict = self.run_crp_sequence(test_complete_with_error=True,
                                        expected_error_code=ERROR_THRESHOLD_MAX_DIFF_EXCEEDED)
        self.complete_to_end()

        assert verdict, 'FAIL: Failed to generate Maximum difference exceeded error.'

        error_code = self.get_error_code_from_tr(block_number=5)

        assert (error_code == ERROR_CODE_MAX_DIFF_EXCEEDED), 'FAIL: Error code not generated - Test should have Error.'

    def test_CRP_quant_logical_process_absolute_diff_error(self):
        """Verify CRP assay behavior with absolute difference error.

        This test verifies that the instrument correctly handles cases where the
        absolute difference between logical test blocks exceeds the maximum allowed value.

        Steps:
            1. Program new lot file with absolute difference error configuration
            2. Setup CRP test with patient details
            3. Verify error detection and handling
            4. Validate error code generation

        Expected Results:
            - System should detect absolute difference exceeded condition
            - Appropriate error message should be displayed
            - Test should be aborted
            - Error code should match expected value
        """
        self.logging.info('*** Test Start: CRP simulated system test - QUANTITATIVE_LOGICAL_PROCESS_ABSOLUTE_DIFF_ERROR.')

        self.run_CRP_verify_max_diff_exceeded_error(file1=CRP_QUANT_LOGICAL_ABSOLUTE_DIFF_ERROR)

        self.logging.info('*** Test Complete: CRP simulated system test - QUANTITATIVE_LOGICAL_PROCESS_ABSOLUTE_DIFF_ERROR.')

    def test_CRP_quant_logical_process_percent_diff_error(self):
        """Verify CRP assay behavior with percentage difference error.

        This test verifies that the instrument correctly handles cases where the
        percentage difference between logical test blocks exceeds the maximum allowed value.

        Steps:
            1. Program new lot file with percentage difference error configuration
            2. Setup CRP test with patient details
            3. Verify error detection and handling
            4. Validate error code generation

        Expected Results:
            - System should detect percentage difference exceeded condition
            - Appropriate error message should be displayed
            - Test should be aborted
            - Error code should match expected value
        """
        self.logging.info('*** Test Start: CRP simulated system test - QUANTITATIVE_LOGICAL_PROCESS_PERCENT_DIFF_ERROR.')

        self.run_CRP_verify_max_diff_exceeded_error(file1=CRP_QUANT_LOGICAL_PERCENT_DIFF_ERROR)

        self.logging.info('*** Test Complete: CRP simulated system test - QUANTITATIVE_LOGICAL_PROCESS_PERCENT_DIFF_ERROR.')

