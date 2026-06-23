"""
Test for NT-proBNP assay threshold check out of range.

This test verifies that the instrument displays an error and aborts the test
when the final signal from all channels is outside the limits specified in the
THRESH_CHECK command in the script.

Reference: S-RD-DOUT-00713 NT-proBNP Assay Procedure Specification
"""

from __future__ import absolute_import
from framework.assay_general.constants import ANIM_MIN_WAIT
from framework.immuno.base_test_NTproBNP import BaseTestNTproBNP
from framework.immuno.immuno_constants import SPSC_COMMAND_ACCEPTED, ERROR, ERROR_THRESH_CHECK_FAILED

NTPROBNP_MOD_THRESH_LIMITS_FILE1 = 'ntprobnp_binaries/Master_NTproBNP_1000243_thresh_check_limits_mod.lct'


class TestNTproBNPResultOutOfThresholdRange(BaseTestNTproBNP):

    def run_NTproBNP_sequence_signal_out_of_threshold_range(self):
        """
        Execute NT-proBNP sequence with signals out of threshold range.

        Simulates the NT-proBNP process, ensuring the instrument throws an error
        if the final signal from all channels is outside the specified threshold.

        Returns:
            bool: True if the error is detected, False otherwise.
        """
        self._wait_for_heating_complete()

        self._simulate_bladder_movements()

        self._wait_for_head_homed_ack()

        self.wait_for_serial_output(SPSC_COMMAND_ACCEPTED,
                                    timeout=240,
                                    error_condition=ERROR)

        result = self.wait_for_serial_output(ERROR_THRESH_CHECK_FAILED,
                                             test_step=False,
                                             timeout=60)

        return result

    def test_NTproBNP_result_out_of_threshold_range(self):
        """
        Validate behavior when NT-proBNP signals are out of threshold range.

        This test simulates the NT-proBNP process, ensuring the instrument throws
        an error and aborts the test if the final signals are outside the specified threshold.

        Raises:
            AssertionError: If the error is not detected, the timeout is incorrect,
                            or the test result is not marked as invalid.
        """
        # Copy the appropriate Lot file from those available.
        assert self.overwrite_and_program_new_lot_file(
            lct_file_path=NTPROBNP_MOD_THRESH_LIMITS_FILE1), 'Error programming new tag.'

        self.logging.info('*** Test Start: NT-proBNP simulated system test - Thresh Check out of range.')

        self.NTproBNP_setup_with_patient_user_setup()

        verdict = self.run_NTproBNP_sequence_signal_out_of_threshold_range()

        self.sleep(ANIM_MIN_WAIT)

        self.clear_error_and_complete_to_end(wait_for_test_screen=False,
                                             finish_from_test_result=False,
                                             open_the_door=False)

        assert verdict, 'FAIL: Error not detected or timeout is incorrect'

        self.logging.info('*** Test Complete: NT-proBNP simulated system test - Thresh Check out of range.')
