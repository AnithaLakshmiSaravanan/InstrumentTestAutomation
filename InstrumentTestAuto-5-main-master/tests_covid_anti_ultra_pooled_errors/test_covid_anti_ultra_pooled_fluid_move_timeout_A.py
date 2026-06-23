"""
This test script verifies that during the Covid Antigen Ultra Pooled Assay, the instrument will time out and
display an error if fluid does not reach Zone A within the specified time limit of 120 seconds.

"""

from __future__ import absolute_import
from __future__ import print_function
from framework.assay_general.constants import ANIM_MIN_WAIT, SAMPLE_DETECTED_ACK
from framework.immuno.base_test_covid_antigen_ultra_pooled import BaseTestCovidAntiUltraPooled
from framework.immuno.immuno_constants import FMOV_BLADDER_EIGHT_TARGET_TWO
from framework.page_objects.errors import ok_button_error038

MAX_TOLERANCE_SECONDS = 0.5
FLUID_MOVE_TIMEOUT_IN_SECONDS = 120.0
FLUID_MOVE_TIMEOUT_MAX_IN_SECONDS = FLUID_MOVE_TIMEOUT_IN_SECONDS + MAX_TOLERANCE_SECONDS


class TestCovidAntiUltraPooledFluidNotDetectedZoneA(BaseTestCovidAntiUltraPooled):

    def covid_antigen_ultra_pooled_setup_no_fluid_move_zone_A(self):
        self.covid_antigen_ultra_pooled_setup_with_patient_user_setup()

        self.self_check_before_covid_antigen_ultra_pooled()

        self._add_sample_immuno(wait_for_value=SAMPLE_DETECTED_ACK)

        time_difference = self.get_response_time_for_fluid_error_message_038(FMOV_BLADDER_EIGHT_TARGET_TWO)

        self.logging.info('Timeout is: {}'.format(time_difference))

        print(time_difference)

        is_on_timeout = False

        if round(float(time_difference), 1) <= FLUID_MOVE_TIMEOUT_MAX_IN_SECONDS:
            is_on_timeout = True

        return is_on_timeout

    def test_covid_anti_ultra_pooled_fluid_not_seen_in_channel_zone_A(self):
        """
        The test simulates a scenario where fluid fails to reach Zone A within the expected time, ensuring the system
        triggers a timeout and raises an error.

        Fluid movement is tracked, confirming the timeout occurs within the
        specified 120-second limit with a small tolerance.

        The test simulates a condition where fluid fails to reach Zone A in time,
        and it verifies that the system handles this by timing out and raising an error.


        """

        self.logging.info(
            '*** Test Start: Covid Antigen Ultra Pooled simulated test - fluid does not reach Zone A before timeout.')

        verdict = self.covid_antigen_ultra_pooled_setup_no_fluid_move_zone_A()

        self.sleep(ANIM_MIN_WAIT)

        self.clear_error_and_complete_to_end(open_the_door=False, specific_error_button=ok_button_error038)

        assert verdict, 'FAIL: Error not detected or timeout is incorrect'

        assert self.is_last_test_invalid(), "FAIL: Expected invalid test result"

        self.logging.info(
            '*** Test Complete: Covid Antigen Ultra Pooled simulated tests - fluid does not reach Zone A before '
            'timeout.')
