'''Test for CRP assay - Fluid Move Too Fast at Zone B.

This test verifies that the instrument correctly handles the situation when fluid is moved to Zone B too quickly.
It ensures that the system behaves as expected and throws the appropriate error.

Key Features:
- Validates the error handling when fluid is moved too fast to Zone B.
- Checks that the appropriate error message is displayed.
'''
from __future__ import absolute_import
import time

from framework.assay_general.constants import ANIM_MIN_WAIT, PLASMA_FILTER, MIN_FLUID_MOVEMENT_WAIT
from framework.immuno.base_test_crp import BaseTestCRP
from framework.immuno.immuno_constants import (FMOV_ALL_BLADDERS_TARGET_THREE, FLUID_POSITION_3,
                                               FMOV_FLUID_CHANNEL_MOVE_FAIL)


class TestCRPFluidDetectedTooFastZoneB(BaseTestCRP):

    def _simulate_fluid_mov_too_fast_in_channels_to_target_B(self):
        """Simulate fluid movement to Zone B at an excessive speed.

        This method simulates the movement of fluid to Zone B faster than the allowed
        speed limit, which should trigger an error condition.
        """
        self.wait_for_serial_output(
            FMOV_ALL_BLADDERS_TARGET_THREE,
            timeout=30,
            test_step=True)

        self.sleep(MIN_FLUID_MOVEMENT_WAIT)

        # Simulate movement to target position three - Fluid is at second contact.
        self._move_fluid_in_all_channels_to_position(FLUID_POSITION_3)

    def crp_setup_fluid_move_too_fast_zone_B(self):
        """Setup for CRP test with fluid moved too fast to Zone B.

        This method prepares the CRP test environment by simulating the movement of fluid to Zone B
        too quickly and checking the response time for the error message.

        Returns:
            tuple: (bool, float) - (True if error is triggered, time taken for error detection)
        """
        self.crp_setup_with_patient_details_no_fluid_move()

        self._perform_wet_ohct_measurements(ohct_filter=PLASMA_FILTER)

        self._simulate_fluid_mov_in_channels_to_target_a()

        self._simulate_fluid_mov_too_fast_in_channels_to_target_B()

        fluid_arrival_time = time.time()

        result = self.wait_for_serial_output(
            FMOV_FLUID_CHANNEL_MOVE_FAIL,
            timeout=30,
            test_step=False,
        )

        fluid_move_error_time = time.time()

        time_taken_for_error = fluid_move_error_time-fluid_arrival_time

        return result, time_taken_for_error

    def test_crp_fluid_move_too_fast_in_channel_zone_B(self):
        """Verify CRP assay behavior when fluid is moved too fast to Zone B.

        This test verifies that the instrument throws an error when fluid is moved to Zone B too quickly.
        It checks that the expected error message is displayed and that the timeout behavior is triggered.

        Steps:
            1. Setup the CRP test with patient details.
            2. Simulate the scenario where fluid is moved to Zone B too fast.
            3. Validate that the appropriate error is thrown.
            4. Ensure that the test result indicates a failure due to fast fluid movement.

        Expected Results:
            - System should detect the excessive fluid movement speed
            - Appropriate error should be thrown
            - Test should be marked as invalid
            - Error detection should occur within 2 seconds
        """
        self.logging.info('*** Test Start: CRP simulated system test - fluid moved too fast to Zone B.')

        verdict, time_taken_for_error = self.crp_setup_fluid_move_too_fast_zone_B()

        self.sleep(ANIM_MIN_WAIT)

        self.clear_error_and_complete_to_end()

        assert verdict, 'ERROR: Error not detected or timeout is incorrect'

        assert self.is_last_test_invalid(), "Expected invalid test result"

        assert time_taken_for_error < 2.0, f"timeout is incorrect, actual time_out is {time_taken_for_error}"

        self.logging.info('*** Test Complete: CRP simulated system tests - fluid moved too fast to Zone B.')
