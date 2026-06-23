"""
NT-proBNP Assay Test - QC Sample

This script defines a test for the NT-proBNP assay using a Quality Control (QC) sample.
The test verifies that the system processes the QC sample correctly and follows the QC
testing protocol.

S-RD-DOUT-00713 - NT-proBNP Assay Processing Specification
"""

from __future__ import absolute_import
from framework.assay_general.constants import PLASMA_FILTER, NO_ERROR_CODE, LIQUID_CONTROL, QC_TEST
from framework.immuno.base_test_NTproBNP import BaseTestNTproBNP


class TestNTproBNPQC(BaseTestNTproBNP):

    def test_NTproBNP_QC_Scheme2(self):
        """
        Simulated system test for NT-proBNP QC process.

        This test simulates the NT-proBNP QC process, verifying that the instrument follows
        the correct QC protocol steps and generates a result on screen.
        Key validations include
        the correct test purpose, sample type, and error code.

        Test Scenario:
            1. Set up the NT-proBNP QC test with plasma filter for Scheme 2.
            2. Run the QC sequence to completion.
            3. Verify the test purpose is set to QC_TEST.
            4. Verify the sample type and error code in the result.

        Assertions:
            - The system generates a result.
            - The recorded test purpose matches QC_TEST.
            - The sample type and error code match expected values.

        Raises: AssertionError: If result generation, test purpose verification, sample type, or error code do not
        meet expectations.
        """

        self.logging.info(
            '*** Test Start: NT-proBNP simulated system test - QC.')

        self.qc_setup_NTproBNP_scheme2(ohct_filter=PLASMA_FILTER)

        verdict = self.run_NTproBNP_sequence()

        self.complete_to_end()

        assert verdict, 'QC test failed'

        test_purpose_result_summary = self._verify_test_purpose_from_tr(expected_test_purpose=QC_TEST)

        assert test_purpose_result_summary, "ERROR: incorrect test purpose recorded in test result"

        result = self._verify_sample_type_and_error_code(error_code_expected=NO_ERROR_CODE,
                                                         sample_type_expected=LIQUID_CONTROL)

        assert result, 'ERROR: Failed to verify Sample type and Error Code.'

        self.logging.info(
            '*** Test Complete: NT-proBNP simulated system test - QC')
