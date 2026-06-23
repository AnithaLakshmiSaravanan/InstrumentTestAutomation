"""
HbA1c Assay Test - Control Assay Out of Range Abort

This test verifies the instrument's behavior when the result from the
internal Control assay falls outside the limits specified in the Lot Calibration File (LCF).
It ensures that the instrument correctly detects this out-of-range condition,
aborts the patient test, and displays an appropriate error.

The Lot Calibration File used for this test (`Master_HbA1c_1000243_ctrl_thresh_limits_mod.lct`)
has intentionally modified Control Assay Threshold Parameters, specifically
reducing the High limit (e.g., from 200,000 to 2,000) to ensure the control assay
result triggers an out-of-range condition.

Reference: S-RD-DOUT-00693 HbA1c Assay Processing Specification
"""

from __future__ import absolute_import
from framework.assay_general.constants import WHOLE_BLOOD_FILTER
from framework.immuno.base_test_hba1c import BaseTestHbA1c


HBA1C_CTRL_ASSAY_LIMITS_MOD_FILE1 = "hba1c_binaries/assay_processing_lcfs/Master_HbA1c_1000243_ctrl_thresh_limits_mod.lct"


class TestHbA1cControlAssayOutOfRange(BaseTestHbA1c):
    """Execute HbA1c sequence and monitor for threshold validation errors.

    This method runs the HbA1c assay sequence while monitoring for threshold
    validation errors. It checks various stages of the process including
    sample processing, quality checks, and result validation.

    Returns:
        bool: True if control assay threshold error is detected, False otherwise
    """

    def test_HbA1c_control_assay_out_of_range(self):
        """Verify HbA1c assay behavior when control result is out of range.

               This test verifies that the instrument checks that the result from the
               control assay is within the limits specified in the Lot Calibration File and
               aborts the test and shows an error if the calibrated control assay result is
               not within the limits specified.

               Steps:
                   1. Setup the HbA1c test with patient details.
                   2. Run the HbA1c sequence and check for control assay results.
                   3. Validate that the appropriate error is thrown when the result is out of range.
                   4. Ensure that the test result indicates a failure due to out-of-range control assay.

               Expected Results:
                   - System should detect out-of-range control assay result
                   - Appropriate error should be thrown
                   - Test should abort with control assay failure
               """
        assert self.overwrite_and_program_new_lot_file(lct_file_path=HBA1C_CTRL_ASSAY_LIMITS_MOD_FILE1), 'Error programming new tag.'

        self.logging.info(
            '*** Test Start: HbA1c simulated system test - Control Assay out of range.')

        self.HbA1c_setup_with_patient_details(sample='Capillary', ohct_filter=WHOLE_BLOOD_FILTER)

        verdict = self.run_HbA1c_sequence(test_control_fail=True)

        self.clear_error_and_complete_to_end()

        assert verdict, 'FAIL: Control Assay out-of-range error not detected or handling is incorrect.'

        self.logging.info(
            '*** Test Complete: HbA1c simulated system test - Control Assay out of range.')




