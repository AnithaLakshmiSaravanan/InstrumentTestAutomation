'''Test for CRP assay - Fluid Move Timeout at Zone C.

This test verifies that the instrument displays an error when fluid in channels is not detected at Zone C
within the specified timeout period. It ensures that the system behaves as expected and handles the timeout
scenario correctly.

Key Features:
- Validates the timeout behavior when fluid is not detected at Zone C.
- Checks that the appropriate error message is displayed.
'''

from __future__ import absolute_import
from framework.assay_general.constants import ANIM_MIN_WAIT, PLASMA_FILTER
from framework.immuno.base_test_crp import BaseTestCRP
from framework.immuno.immuno_constants import FMOV_ALL_BLADDERS_TARGET_FOUR
from framework.page_objects.errors import ok_button_error038

FLUID_MOVE_TIMEOUT_IN_SECONDS = 120.0
FLUID_MOVE_TIMEOUT_MAX_IN_SECONDS = FLUID_MOVE_TIMEOUT_IN_SECONDS + 1.0


class TestCRPFluidNotDetectedZoneC(BaseTestCRP):

    def crp_setup_no_fluid_move_zone_C(self):
        """Setup for CRP test with no fluid movement in Zone C.

        This method prepares the CRP test environment by simulating the absence of fluid movement
        in Zone C and checking the response time for the fluid error message.

        Returns:
            bool: True if the timeout behavior is triggered, False otherwise.
        """
        self.crp_setup_with_patient_details_no_fluid_move()

        self._perform_wet_ohct_measurements(ohct_filter=PLASMA_FILTER)

        self._simulate_fluid_mov_in_channels_to_target_A_and_B()

        time_difference = self.get_response_time_for_fluid_error_message_038(FMOV_ALL_BLADDERS_TARGET_FOUR)

        self.logging.info(f'Timeout is: {time_difference}')

        is_on_timeout = False

        if float(time_difference) < FLUID_MOVE_TIMEOUT_MAX_IN_SECONDS:
            is_on_timeout = True

        return is_on_timeout

    def test_crp_fluid_not_seen_in_channel_zone_C(self):
        """Verify CRP assay behavior when fluid is not detected in Zone C.

        This test steps through the serology process to the point of
        the instrument moving the fluid to Zone C and timing out.

        The Test requires an instrumented device and strip.

        Steps:
            1. Setup the CRP test with patient details.
            2. Simulate the scenario where fluid does not reach Zone C within the timeout period.
            3. Validate that the appropriate error is thrown.
            4. Ensure that the test result indicates a timeout.

        Expected Results:
            - System should detect the absence of fluid movement
            - Appropriate error should be thrown
            - Test should be marked as invalid
        """
        self.logging.info('*** Test Start: CRP simulated system test - fluid does not reach Zone C.')

        verdict = self.crp_setup_no_fluid_move_zone_C()

        self.sleep(ANIM_MIN_WAIT)

        self.clear_error_and_complete_to_end(specific_error_button=ok_button_error038)

        assert verdict, 'ERROR: Error not detected or timeout is incorrect'

        assert self.is_last_test_invalid(), "Expected invalid test result"

        self.logging.info('*** Test Complete: CRP simulated system tests - fluid does not reach Zone C.')


