"""
This test script verifies that during the Covid Antigen Ultra Pooled Assay, the instrument will time out and
display an error if fluid does not reach Zone B within the specified time limit of 23 seconds.

"""

from __future__ import absolute_import
from framework.assay_general.constants import ANIM_MIN_WAIT
from framework.immuno.base_test_covid_antigen_ultra_pooled import BaseTestCovidAntiUltraPooled
from framework.immuno.immuno_constants import FMOV_BLADDER_EIGHT_TARGET_THREE
from framework.page_objects.errors import ok_button_error038

MAX_TOLERANCE_SECONDS = 0.5
FLUID_MOVE_TIMEOUT_IN_SECONDS = 23.0
FLUID_MOVE_TIMEOUT_MAX_IN_SECONDS = FLUID_MOVE_TIMEOUT_IN_SECONDS + MAX_TOLERANCE_SECONDS


class TestCovidAntiUltraPooledFluidNotDetectedZoneB(BaseTestCovidAntiUltraPooled):

    def run_covid_antigen_ultra_pooled_sequence_no_fluid_move_zone_B(self):
        time_difference = self.get_response_time_for_fluid_error_message_038(FMOV_BLADDER_EIGHT_TARGET_THREE)

        self.logging.info('Timeout is: {}'.format(time_difference))

        is_on_timeout = False

        if float(time_difference) < FLUID_MOVE_TIMEOUT_MAX_IN_SECONDS:
            is_on_timeout = True

        return is_on_timeout

    def test_covid_anti_ultra_pooled_fluid_not_seen_in_channel_zone_B(self):
        """
        The test simulates a scenario where fluid fails to reach Zone B within the expected time, ensuring the system
        triggers a timeout and raises an error.

        Fluid movement is tracked, confirming the timeout occurs within the
        specified 23-second limit with a small tolerance.

        The test simulates a condition where fluid fails to reach Zone B in time,
        and it verifies that the system handles this by timing out and raising an error.

        """

        self.logging.info(
            '*** Test Start: Covid antigen ultra pooled simulated test - fluid does not reach Zone B before timeout.')

        self.covid_antigen_ultra_pooled_setup_with_patient_details()

        verdict = self.run_covid_antigen_ultra_pooled_sequence_no_fluid_move_zone_B()

        self.sleep(ANIM_MIN_WAIT)

        self.clear_error_and_complete_to_end(specific_error_button=ok_button_error038)

        assert verdict, 'FAIL: Error not detected or timeout is incorrect'

        assert self.is_last_test_invalid(), "FAIL: Expected invalid test result"

        self.logging.info('*** Test Complete: Covid antigen ultra pooled simulated test - fluid does not reach Zone B '
                          'before timeout.')
