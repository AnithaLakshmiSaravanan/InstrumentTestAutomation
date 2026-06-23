"""
Test for NT-proBNP assay fluid movement detected too fast at Zone C.

This test verifies that the instrument displays an error and aborts the test
if the arrival of fluid is detected at Zone C for all channels faster than
2 seconds after commencing the bladder drive.

Reference: S-RD-DOUT-00713 NT-proBNP Assay Procedure Specification
"""
from __future__ import absolute_import
import time

from framework.assay_general.constants import ANIM_MIN_WAIT, PLASMA_FILTER
from framework.immuno.base_test_NTproBNP import BaseTestNTproBNP
from framework.immuno.immuno_constants import FMOV_FLUID_CHANNEL_MOVE_FAIL


class TestNTproBNPFluidDetectedTooFastZoneC(BaseTestNTproBNP):

    def NTproBNP_setup_fluid_move_too_fast_zone_C(self):
        """
        Set up NT-proBNP test with fluid moving too fast to Zone C.

        Simulates the NT-proBNP process to the point of fluid movement to Zone C,
        ensuring the system throws an error if fluid is detected too quickly.

        Returns:
            tuple: (bool, float) indicating if the error was detected and the time taken.
        """
        self.NTproBNP_setup_with_patient_details_no_fluid_move()

        self._perform_wet_ohct_measurements(ohct_filter=PLASMA_FILTER)

        self._simulate_fluid_mov_in_channels_to_target_a()

        self._simulate_fluid_mov_in_all_channels_to_target_b()

        self.wait_for_serial_output(wait_for_value="DELAY 120000;",
                                    timeout=400,
                                    test_step=True)

        self._simulate_fluid_mov_too_fast_in_channels_to_target_C()

        fluid_arrival_time = time.time()

        result = self.wait_for_serial_output(FMOV_FLUID_CHANNEL_MOVE_FAIL,
                                             timeout=30,
                                             test_step=False)

        fluid_move_error_time = time.time()

        time_taken_for_error = fluid_move_error_time - fluid_arrival_time

        return result, time_taken_for_error

    def test_NTproBNP_fluid_detected_too_fast_in_channel_zone_C(self):
        """
        Validate behavior when fluid is detected too fast at Zone C.

        This test simulates the NT-proBNP process, ensuring the instrument throws
        an error and aborts the test if fluid is detected at Zone C faster than
        2 seconds after starting the bladder drive.

        Raises:
            AssertionError: If the error is not detected, the timeout is incorrect,
                            or the test result is not marked as invalid.
        """
        self.logging.info(
            '*** Test Start: NT-proBNP simulated smoke test - fluid reaches Zone C too fast.')

        verdict, time_taken_for_error = self.NTproBNP_setup_fluid_move_too_fast_zone_C()

        self.sleep(ANIM_MIN_WAIT)

        self.clear_error_and_complete_to_end()

        assert verdict, 'FAIL: Error not detected or timeout is incorrect'

        assert self.is_last_test_invalid(), "Expected invalid test result"

        assert time_taken_for_error < 1.0, "timeout is incorrect, actual time_out is {}".format(time_taken_for_error)

        self.logging.info(
            '*** Test Complete: NT-proBNP simulated smoke tests - fluid reaches Zone C too fast.')
