'''Test for CRP assay - Fluid Move Too Fast at Zone C.

This test verifies that the instrument correctly handles the situation when fluid is moved to Zone C too quickly.
It ensures that the system behaves as expected and throws the appropriate error.

Key Features:
- Validates the error handling when fluid is moved too fast to Zone C.
- Checks that the appropriate error message is displayed.
'''
from __future__ import absolute_import
import time
from framework.assay_general.constants import ANIM_MIN_WAIT, MIN_FLUID_MOVEMENT_WAIT, PLASMA_FILTER
from framework.immuno.base_test_crp import BaseTestCRP
from framework.immuno.immuno_constants import (FMOV_ALL_BLADDERS_TARGET_FOUR, FLUID_POSITION_4,
                                               FMOV_FLUID_CHANNEL_MOVE_FAIL)


class TestCRPFluidDetectedTooFastZoneC(BaseTestCRP):

    def _simulate_fluid_mov_too_fast_in_channels_to_target_C(self):
        """Simulate fluid movement to Zone C at an excessive speed.

        This method simulates the movement of fluid to Zone C faster than the allowed
        speed limit, which should trigger an error condition.
        """
        self.wait_for_serial_output(
            FMOV_ALL_BLADDERS_TARGET_FOUR,
            timeout=30,
            test_step=True)

        self.sleep(MIN_FLUID_MOVEMENT_WAIT)

        # Simulate movement to target position three - Fluid is at third contact.
        self._move_fluid_in_all_channels_to_position(FLUID_POSITION_4)

    def run_crp_sequence_fluid_move_too_fast_zone_C(self):
        """Execute CRP test sequence with fluid moved too fast to Zone C.

        This method prepares and runs the CRP test sequence, simulating fluid movement
        to Zone C too quickly and monitoring the error response time.

        Returns:
            tuple: (bool, float) - (True if error is triggered, time taken for error detection)
        """
        self.crp_setup_with_patient_details_no_fluid_move()

        self._perform_wet_ohct_measurements(ohct_filter=PLASMA_FILTER)

        self._simulate_fluid_mov_in_channels_to_target_A_and_B()

        self._simulate_fluid_mov_too_fast_in_channels_to_target_C()

        fluid_arrival_time = time.time()

        result = self.wait_for_serial_output(
            FMOV_FLUID_CHANNEL_MOVE_FAIL,
            timeout=30,
            test_step=False,
        )

        fluid_move_error_time = time.time()

        time_taken_for_error = fluid_move_error_time-fluid_arrival_time

        return result, time_taken_for_error

    def test_crp_fluid_detected_too_fast_in_channel_zone_C(self):
        """Verify CRP assay behavior when fluid is moved too fast to Zone C.

        This test verifies that the instrument throws an error when fluid is moved to Zone C too quickly.
        It checks that the expected error message is displayed and that the timeout behavior is triggered.

        Steps:
            1. Setup the CRP test with patient details.
            2. Simulate the scenario where fluid is moved to Zone C too fast.
            3. Validate that the appropriate error is thrown.
            4. Ensure that the test result indicates a failure due to fast fluid movement.

        Expected Results:
            - System should detect the excessive fluid movement speed
            - Appropriate error should be thrown
            - Test should be marked as invalid
            - Error detection should occur within 1 second
        """
        self.logging.info('*** Test Start: CRP simulated system test - fluid reaches Zone C too fast.')

        verdict, time_taken_for_error = self.run_crp_sequence_fluid_move_too_fast_zone_C()

        self.sleep(ANIM_MIN_WAIT)

        self.clear_error_and_complete_to_end()

        assert verdict, 'ERROR: Error not detected or timeout is incorrect'

        assert self.is_last_test_invalid(), "Expected invalid test result"

        assert time_taken_for_error < 1.0, f"timeout is incorrect, actual time_out is {time_taken_for_error}"

        self.logging.info('*** Test Complete: CRP simulated system tests - fluid reaches Zone C too fast.')
