"""
Test for HbA1c assay - Fluid Move Timeout (Zone C).

This test verifies that the instrument displays an error when fluid in channels
is not detected at Zone C within the specified timeout period (40 seconds).
It ensures that the system behaves as expected and correctly handles this
fluid detection timeout scenario.

Key Features:
- Validates the timeout behavior when fluid is not detected at Zone C.
- Checks that the appropriate error message is displayed and the test is marked invalid.

Reference: S-RD-DOUT-00693  HbA1c Assay Processing Specification
"""

from __future__ import absolute_import
from framework.assay_general.constants import ANIM_MIN_WAIT, WHOLE_BLOOD_FILTER
from framework.immuno.base_test_hba1c import BaseTestHbA1c
from framework.immuno.immuno_constants import FMOV_ALL_BLADDERS_TARGET_FOUR
from framework.page_objects.errors import ok_button_error038

FLUID_MOVE_TIMEOUT_IN_SECONDS = 10.0
FLUID_MOVE_TIMEOUT_MAX_IN_SECONDS = FLUID_MOVE_TIMEOUT_IN_SECONDS + 1.0


class TestHbA1cFluidNotDetectedZoneC(BaseTestHbA1c):

    def HbA1c_setup_no_fluid_move_zone_C(self) -> bool:
        """Setup for HbA1c test with no fluid movement in Zone C.

        This method prepares the HbA1c test environment by simulating the absence of fluid movement
        in Zone C and checking the response time for the fluid error message.

        Returns:
            bool: True if the timeout behavior is triggered, False otherwise.
        """
        self.HbA1c_setup_with_patient_details_no_fluid_move()

        self._perform_wet_ohct_measurements(ohct_filter=WHOLE_BLOOD_FILTER)

        self._simulate_fluid_mov_in_all_channels_to_target_A_and_B()

        time_difference = self.get_response_time_for_fluid_error_message_038(FMOV_ALL_BLADDERS_TARGET_FOUR)

        self.logging.info(f'Measured timeout for fluid not detected at Zone C: {time_difference} seconds.')

        is_on_timeout = False

        if float(time_difference) < FLUID_MOVE_TIMEOUT_MAX_IN_SECONDS:
            is_on_timeout = True

        return is_on_timeout

    def test_HbA1c_fluid_not_seen_in_channel_zone_C(self):
        """Verify HbA1c assay behavior when fluid is not detected in Zone C.

                           This test steps through the serology process to the point of
                           the instrument moving the fluid to Zone C and timing out.

                           The Test requires an instrumented device and strip.

                           Steps:
                               1. Setup the HbA1c test with patient details.
                               2. Simulate the scenario where fluid does not reach Zone C within the timeout period.
                               3. Validate that the appropriate error is thrown.
                               4. Ensure that the test result indicates a timeout.

                           Expected Results:
                               - System should detect the absence of fluid movement
                               - Appropriate error should be thrown
                               - Test should be marked as invalid
                           """
        self.logging.info('*** Test Start: HbA1c simulated system test - fluid does not reach Zone C within 40 seconds.')

        verdict = self.HbA1c_setup_no_fluid_move_zone_C()

        self.sleep(ANIM_MIN_WAIT)

        self.clear_error_and_complete_to_end(specific_error_button=ok_button_error038)

        assert verdict, 'FAIL: Fluid not detected at Zone C error not detected or timeout is incorrect.'

        assert self.is_last_test_invalid(), "FAIL: Expected invalid test result after fluid not detected timeout."

        self.logging.info('*** Test Complete: HbA1c simulated system test - fluid does not reach Zone C within 40 seconds.')

