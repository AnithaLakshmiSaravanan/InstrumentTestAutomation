"""
This test script verifies that the Covid Antigen & RSV Assay instrument will time out and display an error when fluid
does not reach Zone A within the specified time limit of 15 seconds.

"""

from __future__ import absolute_import
from framework.assay_general.constants import ANIM_MIN_WAIT
from framework.immuno.base_test_covid_antigen_rsv import BaseTestCovidAntiRSV
from framework.immuno.immuno_constants import FMOV_ALL_BLADDERS_TARGET_TWO
from framework.page_objects.errors import ok_button_error038

FLUID_MOVE_TIMEOUT_IN_SECONDS = 15.0
TIMEOUT_TOLERANCE_IN_SECONDS = 1.0
FLUID_MOVE_TIMEOUT_MAX_IN_SECONDS = FLUID_MOVE_TIMEOUT_IN_SECONDS + TIMEOUT_TOLERANCE_IN_SECONDS


class TestCovidAntiRSVFluidNotDetectedZoneA(BaseTestCovidAntiRSV):

    def covid_anti_rsv_setup_no_fluid_move_zone_A(self):
        self.covid_antigen_rsv_setup_with_patient_details_no_fluid_move()

        time_difference = self.get_response_time_for_fluid_error_message_038(FMOV_ALL_BLADDERS_TARGET_TWO)

        self.logging.info('Timeout is: {}'.format(time_difference))

        is_on_timeout = False

        if float(time_difference) < FLUID_MOVE_TIMEOUT_MAX_IN_SECONDS:
            is_on_timeout = True

        return is_on_timeout

    def test_covid_anti_rsv_fluid_not_seen_in_channel_zone_A(self):
        """
           The test simulates a scenario where fluid fails to reach Zone A within the expected time, ensuring the system
           triggers a timeout and raises an error.

           Fluid movement is tracked, confirming the timeout occurs within the
           specified 15-second limit with a small tolerance.

           The test simulates a condition where fluid fails to reach Zone A in time,
           and it verifies that the system handles this by timing out and raising an error.

           """

        self.logging.info(
            '*** Test Start: Covid Antigen/RSV simulated test - fluid does not reach Zone A before timeout.')

        verdict = self.covid_anti_rsv_setup_no_fluid_move_zone_A()

        self.sleep(ANIM_MIN_WAIT)

        self.clear_error_and_complete_to_end(specific_error_button=ok_button_error038)

        assert verdict, 'ERROR: Error not detected or timeout is incorrect'

        assert self.is_last_test_invalid(), "Expected invalid test result"

        self.logging.info(
            '*** Test Complete: Covid Antigen/RSV simulated test - fluid does not reach Zone A before timeout.')
