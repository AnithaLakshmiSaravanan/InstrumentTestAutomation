"""
DDIMER Assay Test - QC Sample

This script defines a test for the DDIMER assay using a Quality Control (QC) sample.
The test verifies that the system processes the QC sample correctly and follows the QC
testing protocol.

S-RD-DOUT-00141-D-Dimer Assay Processing Specification
"""

from __future__ import absolute_import
from framework.immuno.base_test_ddimer import BaseTestDDimer
from framework.assay_general.constants import PLASMA_FILTER, NO_ERROR_CODE, LIQUID_CONTROL, QC_TEST


class TestDdimerQC(BaseTestDDimer):
    def test_DDIMER_QC(self):
        """
               Simulated system test for DDIMER QC process.

               This test simulates the DDIMER QC process, verifying that the instrument follows
               the correct QC protocol steps and generates a result on screen.
               Key validations include
               the correct test purpose, sample type, and error code.

               Test Scenario:
                   1. Set up the DDIMER QC test with plasma filter for Scheme 2.
                   2. Run the QC sequence to completion.
                   3. Verify the test purpose is set to QC_TEST.
                   4. Verify the sample type and error code in the result.

               Assertions:
                   - The system generates a result.
                   - The recorded test purpose matches QC_TEST.
                   - The sample type and error code match expected values.

               Raises: AssertionError: If result generation, test purpose verification, sample type, or error code do not
               meet """
        self.logging.info(
            "*** Test Start: DDIMER simulated system test - QC."
        )

        self.qc_setup_ddimer_scheme2(ohct_filter=PLASMA_FILTER)

        verdict = self.run_ddimer_sequence()

        self.complete_to_end()

        assert verdict, (
            "QC test failed - Check if QOS is negative."
        )

        test_purpose_result_summary = self._verify_test_purpose_from_tr(expected_test_purpose=QC_TEST)

        assert test_purpose_result_summary, "ERROR: incorrect test purpose recorded in test result"

        result = self._verify_sample_type_and_error_code(
            error_code_expected=NO_ERROR_CODE,
            sample_type_expected=LIQUID_CONTROL)

        assert result, "ERROR: Failed to verify Sample type and Error Code."

        displayed_units = self.get_units_from_tr(block_number=2)
        expected_units = self.get_units_from_lot_file(result_index_number=3)

        assert displayed_units == expected_units, (
            f"Displayed units {displayed_units} in the test result, do not match to the units "
            f"{expected_units} specified in LCF ")

        self.logging.info(
            "*** Test Complete: DDIMER simulated system test - QC.")

