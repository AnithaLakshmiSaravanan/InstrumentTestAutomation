"""
Test for NT-proBNP assay result check out of range.

This test verifies that the instrument displays an error and aborts the test
when the final signal from all channels is outside the threshold check limit
specified in the lot file for the NT-proBNP assay.

Reference: S-RD-DOUT-00713 NT-proBNP Assay Procedure Specification
"""

from __future__ import absolute_import
from framework.assay_general.constants import ANIM_MIN_WAIT, WHOLE_BLOOD_FILTER
from framework.immuno.base_test_NTproBNP import BaseTestNTproBNP
from framework.immuno.immuno_constants import (SPSC_COMMAND_ACCEPTED, ERROR, QOS_COMMAND, ERROR_THRESH_CHECK_FAILED)

NT_PRO_BNP_RESULT_CHECK_LIMITS_FILE_1 = "ntprobnp_binaries/Master_NTproBNP_1000243_result_check_limits.lct"


class TestNTproBNPResultOutOfThresholdRange(BaseTestNTproBNP):

    def run_NTproBNP_sequence_signal_out_of_threshold_range(self):
        """
        Execute NT-proBNP sequence with signals out of threshold range.

        Simulates the NT-proBNP process, ensuring the instrument throws an error
        if the final signal from all channels is outside the specified threshold.

        Returns:
            bool: True if the error is detected, False otherwise.
        """
        self._simulate_fluid_mov_in_all_channels_to_target_a()

        self._simulate_fluid_mov_in_all_channels_to_target_b()

        self.wait_for_serial_output(wait_for_value="DELAY 120000;",
                                    timeout=300,
                                    test_step=True)

        self._simulate_fluid_mov_in_all_channels_to_target_c()

        self._turn_on_NTproBNP_sample_LEDs()

        self.wait_for_serial_output(SPSC_COMMAND_ACCEPTED,
                                    timeout=240,
                                    error_condition=ERROR)

        self.wait_for_serial_output(QOS_COMMAND,
                                    test_step=False,
                                    timeout=60)

        result = self.wait_for_serial_output(ERROR_THRESH_CHECK_FAILED,
                                             test_step=False,
                                             timeout=30)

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
        assert self.overwrite_and_program_new_lot_file(
            lct_file_path=NT_PRO_BNP_RESULT_CHECK_LIMITS_FILE_1), 'Error programming new tag.'

        self.logging.info(
            '*** Test Start: NT-proBNP simulated smoke test - Result Check out of range.')

        self.NTproBNP_setup_with_patient_details(sample='Capillary', ohct_filter=WHOLE_BLOOD_FILTER)

        verdict = self.run_NTproBNP_sequence_signal_out_of_threshold_range()

        self.sleep(ANIM_MIN_WAIT)

        self.clear_error_and_complete_to_end()

        assert verdict, 'FAIL: Error not detected or timeout is incorrect'

        assert self.is_last_test_invalid(), "Expected invalid test result"

        self.logging.info(
            '*** Test Complete: NT-proBNP simulated smoke tests - Result Check out of range.')
