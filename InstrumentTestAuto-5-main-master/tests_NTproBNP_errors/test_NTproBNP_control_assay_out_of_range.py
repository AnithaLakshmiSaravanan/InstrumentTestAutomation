"""
Test for NT-proBNP assay control assay out of range.

This test verifies that the instrument aborts the test and displays an error
when the control assay result is outside the specified limits in the Lot Calibration File.

Reference: S-RD-DOUT-00713 NT-proBNP Assay Procedure Specification
"""
from __future__ import absolute_import
from framework.assay_general.constants import WHOLE_BLOOD_FILTER
from framework.immuno.base_test_NTproBNP import BaseTestNTproBNP

NT_PRO_BNP_CTRL_ASSAY_LIMITS_MOD_FILE1 = "ntprobnp_binaries/Master_NTproBNP_1000243_ctrl_thresh_limits_mod.lct"


class TestNTproBNPControlAssayOutOfRange(BaseTestNTproBNP):

    def test_NTproBNP_control_assay_out_of_range(self):
        """
        Validate behavior when control assay result is out of range.

        This test simulates the NT-proBNP process, ensuring the instrument
        throws an error and aborts the test if the control assay result
        is not within the specified limits.

        Raises:
            AssertionError: If the error is not detected or the test is not aborted.
        """
        # Copy the appropriate Lot file from those available.
        assert self.overwrite_and_program_new_lot_file(
            lct_file_path=NT_PRO_BNP_CTRL_ASSAY_LIMITS_MOD_FILE1), 'Error programming new tag.'

        self.logging.info(
            '*** Test Start: NT-proBNP simulated system test - Control Assay out of range.')

        self.NTproBNP_setup_with_patient_details(sample='Capillary', ohct_filter=WHOLE_BLOOD_FILTER)

        verdict = self.run_NTproBNP_sequence(test_control_fail=True)

        self.clear_error_and_complete_to_end()

        assert verdict, 'NT-proBNP failed to generate result - Check if QOS is negative.'

        self.logging.info(
            '*** Test Complete: NT-proBNP simulated system test - Control Assay out of range.')
