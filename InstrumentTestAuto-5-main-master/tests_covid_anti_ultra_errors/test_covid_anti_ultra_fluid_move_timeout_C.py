"""
This test script verifies that the Covid Antigen Ultra Assay instrument will time out and display an error when fluid
does not reach Zone C within the specified time limit of 12 seconds.
"""

from __future__ import absolute_import
from framework.assay_general.constants import ANIM_MIN_WAIT
from framework.immuno.base_test_covid_antigen_ultra import BaseTestCovidAntiUltra
from framework.immuno.immuno_constants import (FMOV_BLADDER_EIGHT_TARGET_FOUR, FMOV_BLADDER_EIGHT_TARGET_THREE,
                                               FLUID_POSITION_3)
from framework.page_objects.errors import ok_button_error038

FLUID_MOVE_TIMEOUT_IN_SECONDS = 12.0
TOLERANCE_SECS = 1.0
FLUID_MOVE_TIMEOUT_MAX_IN_SECONDS = FLUID_MOVE_TIMEOUT_IN_SECONDS + TOLERANCE_SECS


class TestCovidAntiUltraFluidNotDetectedZoneC(BaseTestCovidAntiUltra):

    def covid_antigen_ultra_setup_no_fluid_move_zone_C(self):
        self.covid_antigen_ultra_setup_with_patient_details()

        self._simulate_fluid_mov_in_channel_to_position_ultra(channel=4,
                                                              target_position=FLUID_POSITION_3,
                                                              wait_for_value=FMOV_BLADDER_EIGHT_TARGET_THREE)

        time_difference = self.get_response_time_for_fluid_error_message_038(FMOV_BLADDER_EIGHT_TARGET_FOUR)

        self.logging.info('Timeout is: {}'.format(time_difference))

        is_on_timeout = False

        if float(time_difference) < FLUID_MOVE_TIMEOUT_MAX_IN_SECONDS:
            is_on_timeout = True

        return is_on_timeout

    def test_covid_antigen_ultra_fluid_not_seen_in_channel_zone_c(self):
        """
        The test simulates a scenario where fluid fails to reach Zone C within the expected time, ensuring the system
        triggers a timeout and raises an error.

        Fluid movement is tracked, confirming the timeout occurs within the
        specified 12-second limit with a small tolerance.

        The test simulates a condition where fluid fails to reach Zone C in time,
        and it verifies that the system handles this by timing out and raising an error.

        """

        self.logging.info(
            '*** Test Start: Covid antigen ultra simulated smoke test - fluid does not reach Zone C.')

        verdict = self.covid_antigen_ultra_setup_no_fluid_move_zone_C()

        self.sleep(ANIM_MIN_WAIT)

        self.clear_error_and_complete_to_end(specific_error_button=ok_button_error038)

        assert verdict, 'FAIL: Error not detected or timeout is incorrect'

        assert self.is_last_test_invalid(), "FAIL: Expected invalid test result"

        self.logging.info('*** Test Complete: Covid antigen ultra simulated smoke tests'
                          ' - fluid does not reach Zone C.')
