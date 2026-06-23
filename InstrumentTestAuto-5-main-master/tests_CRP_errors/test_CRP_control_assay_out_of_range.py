'''Test for CRP assay - Control Assay Out of Range.

This test verifies that the CRP assay process correctly handles the situation when the control assay result
is out of the specified range. It ensures that the system behaves as expected and throws the appropriate error.

Key Features:
- Validates the error handling when the control assay result is out of range.
- Checks that the expected error message is displayed.
'''

from __future__ import absolute_import
from framework.assay_general.constants import WHOLE_BLOOD_FILTER, SCRIPT_COMPLETE
from framework.immuno.base_test_crp import BaseTestCRP
from framework.immuno.immuno_constants import (ERROR_TEST_CONTROL_FAIL,
                                               ERROR, SPSC_COMMAND_ACCEPTED,
                                               ERROR_THRESH_CHECK_FAILED, QOS_COMMAND,
                                               RESULT_CHECK_OK_MESSAGE)

CRP_CTRL_ASSAY_LIMITS_MOD_FILE1 = "crp_binaries/assay_processing_lcfs/Master_CRP_1000243_ctrl_thresh_limits_mod.lct"


class TestCRPControlAssayOutOfRange(BaseTestCRP):

    def run_crp_sequence_and_catch_threshold_error(self):
        """Execute CRP sequence and monitor for threshold validation errors.

        This method runs the CRP assay sequence while monitoring for threshold
        validation errors. It checks various stages of the process including
        sample processing, quality checks, and result validation.

        Returns:
            bool: True if control assay threshold error is detected, False otherwise
        """
        self._turn_on_sample_leds()

        self.wait_for_serial_output(SPSC_COMMAND_ACCEPTED,
                                    timeout=240,
                                    error_condition=ERROR)

        self.wait_for_serial_output(QOS_COMMAND,
                                    test_step=False,
                                    timeout=60)

        self.wait_for_serial_output(RESULT_CHECK_OK_MESSAGE,
                                    test_step=False,
                                    timeout=60,
                                    error_condition=ERROR_THRESH_CHECK_FAILED)

        self.wait_for_serial_output(SPSC_COMMAND_ACCEPTED,
                                    timeout=240,
                                    error_condition=ERROR)

        self.wait_for_serial_output(QOS_COMMAND,
                                    test_step=False,
                                    timeout=60)

        self.wait_for_serial_output(SCRIPT_COMPLETE,
                                    timeout=90,
                                    error_condition=ERROR)

        result = self.wait_for_serial_output(ERROR_TEST_CONTROL_FAIL,
                                             test_step=False,
                                             timeout=100)

        return result

    def test_crp_control_assay_out_of_range(self):
        """Verify CRP assay behavior when control result is out of range.

        This test verifies that the instrument checks that the result from the
        control assay is within the limits specified in the Lot Calibration File and
        aborts the test and shows an error if the calibrated control assay result is
        not within the limits specified.

        Steps:
            1. Setup the CRP test with patient details.
            2. Run the CRP sequence and check for control assay results.
            3. Validate that the appropriate error is thrown when the result is out of range.
            4. Ensure that the test result indicates a failure due to out-of-range control assay.

        Expected Results:
            - System should detect out-of-range control assay result
            - Appropriate error should be thrown
            - Test should abort with control assay failure
        """
        self.logging.info('*** Test Start: CRP simulated system test - Control Assay Out of Range.')

        # Copy the appropriate Lot file from those available.
        assert self.overwrite_and_program_new_lot_file(lct_file_path=CRP_CTRL_ASSAY_LIMITS_MOD_FILE1), 'Error programming new tag.'

        self.crp_setup_with_patient_details(sample='Capillary', ohct_filter=WHOLE_BLOOD_FILTER)

        verdict = self.run_crp_sequence_and_catch_threshold_error()

        self.clear_error_and_complete_to_end()

        assert verdict, 'CRP failed to generate result - Check if QOS is negative.'

        self.logging.info('*** Test Complete: CRP simulated system test - Control Assay Out of Range.')

