'''Test for CRP assay - Quantitative Logical Process Compare Type 2 and No Result.

This test verifies that the instrument correctly handles cases where a quantitative
logical process comparison between Type 2 and no result conditions occurs. It ensures
proper error detection and handling behavior.

Key Features:
- Validates error handling for Type 2 comparison with no result
- Verifies error code generation and reporting
- Ensures proper test abortion behavior
'''

from __future__ import absolute_import
from framework.assay_general.constants import WHOLE_BLOOD_FILTER, ERROR_CODE_QUANTITATIVE_LOGICAL_PROCESS_NO_RESULT_FOUND
from framework.immuno.base_test_crp import BaseTestCRP
from framework.immuno.immuno_constants import CRP_HEADER_FILE, ERROR_QUANTITATIVE_LOGICAL_PROCESS_NO_RESULT_FOUND

CRP_QUANT_LOGICAL_COMPARE_TYPE_2_AND_NO_RESULT = "crp_binaries/assay_processing_lcfs/Master_CRP_1000243_quant_logical_compare_type2_and_no_result.lct"


class TestCRPQuantLogicalProcessCompareType2AndNoResult(BaseTestCRP):


    def test_CRP_quant_logical_compare_type_2_and_no_result(self):
        """Verify CRP assay behavior with Type 2 comparison and no result error.

        This test verifies that the instrument correctly handles cases where a
        quantitative logical process comparison between Type 2 and no result
        conditions occurs.

        Steps:
            1. Program new lot file with Type 2 comparison and no result configuration
            2. Setup CRP test with patient details
            3. Verify error detection and handling
            4. Validate error code generation

        Expected Results:
            - System should detect Type 2 comparison with no result condition
            - Appropriate error message should be displayed
            - Test should be aborted
            - Error code should match expected value (2238)
        """
        self.logging.info('*** Test Start: CRP simulated system test - QUANTITATIVE_LOGICAL_PROCESS_COMPARE_TYPE_2_AND_NO_RESULT_ERROR.')

        assert self.overwrite_and_program_new_lot_file(lct_file_path=CRP_QUANT_LOGICAL_COMPARE_TYPE_2_AND_NO_RESULT), 'Error programming new tag.'

        self.crp_setup_with_patient_details(sample='Capillary', ohct_filter=WHOLE_BLOOD_FILTER)

        verdict = self.run_crp_sequence(test_complete_with_error=True,
                                        expected_error_code=ERROR_QUANTITATIVE_LOGICAL_PROCESS_NO_RESULT_FOUND)

        self.complete_to_end()

        assert verdict, 'FAIL: Failed to generate error code 2238 - ERROR_CODE_QUANTITATIVE_LOGICAL_PROCESS_NO_RESULT_FOUND'

        error_code = self.get_error_code_from_tr(block_number=5)

        assert (error_code == ERROR_CODE_QUANTITATIVE_LOGICAL_PROCESS_NO_RESULT_FOUND), 'FAIL: Error code not generated - Test should have Error.'

        self.logging.info('*** Test Complete: CRP simulated system test - QUANTITATIVE_LOGICAL_PROCESS_COMPARE_TYPE_2_AND_NO_RESULT_ERROR.')
