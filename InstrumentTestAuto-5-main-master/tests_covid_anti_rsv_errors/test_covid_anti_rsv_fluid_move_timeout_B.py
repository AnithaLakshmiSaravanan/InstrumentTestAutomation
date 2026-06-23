"""
This test script verifies that the Covid Antigen & RSV Assay instrument will time out and display an error when fluid
does not reach Zone B within the specified time limit of 10 seconds.
"""

from __future__ import absolute_import
from framework.assay_general.constants import ANIM_MIN_WAIT
from framework.immuno.base_test_covid_antigen_rsv import BaseTestCovidAntiRSV
from framework.immuno.immuno_constants import (FMOV_ALL_BLADDERS_TARGET_THREE, SPSC_COMMAND_ACCEPTED,
                                               ERROR, ERROR_THRESH_CHECK_FAILED,
                                               QOS_OK_MESSAGE, RESULT_CHECK_OK_MESSAGE)
from framework.page_objects.errors import ok_button_error038

FLUID_MOVE_TIMEOUT_IN_SECONDS = 10.0
TIMEOUT_TOLERANCE_IN_SECONDS = 1.0
FLUID_MOVE_TIMEOUT_MAX_IN_SECONDS = FLUID_MOVE_TIMEOUT_IN_SECONDS + TIMEOUT_TOLERANCE_IN_SECONDS


class TestCovidAntiRSVFluidNotDetectedZoneB(BaseTestCovidAntiRSV):

    def run_covid_antigen_rsv_sequence_no_fluid_move_zone_B(self):
        self._simulate_fluid_mov_in_all_channels_to_target_a()

        self.wait_for_serial_output(SPSC_COMMAND_ACCEPTED,
                                    timeout=120,
                                    error_condition=ERROR,
                                    test_step=True)

        self._turn_on_covid_sample_leds()

        self.wait_for_serial_output(QOS_OK_MESSAGE,
                                    test_step=True,
                                    timeout=60)

        self.wait_for_serial_output(RESULT_CHECK_OK_MESSAGE,
                                    test_step=True,
                                    timeout=60,
                                    error_condition=ERROR_THRESH_CHECK_FAILED)

        self.wait_for_serial_output('RSP:{TYPE:FDM',
                                    timeout=60,
                                    test_step=True)

        time_difference = self.get_response_time_for_fluid_error_message_038(FMOV_ALL_BLADDERS_TARGET_THREE)

        self.logging.info('Timeout is: {}'.format(time_difference))

        is_on_timeout = False

        if float(time_difference) < FLUID_MOVE_TIMEOUT_MAX_IN_SECONDS:
            is_on_timeout = True

        return is_on_timeout

    def test_covid_anti_rsv_fluid_not_seen_in_channel_zone_B(self):
        """
         The test simulates a scenario where fluid fails to reach Zone B within the expected time, ensuring the system
         triggers a timeout and raises an error.

         Fluid movement is tracked, confirming the timeout occurs within the
         specified 10-second limit with a small tolerance.

         The test simulates a condition where fluid fails to reach Zone B in time,
         and it verifies that the system handles this by timing out and raising an error.

         """

        self.logging.info(
            '*** Test Start: Covid Antigen/RSV simulated test - fluid does not reach Zone B before timeout.')

        self.covid_antigen_rsv_setup_no_patient_details()

        verdict = self.run_covid_antigen_rsv_sequence_no_fluid_move_zone_B()

        self.sleep(ANIM_MIN_WAIT)

        self.clear_error_and_complete_to_end(specific_error_button=ok_button_error038)

        assert verdict, 'ERROR: Error not detected or timeout is incorrect'

        assert self.is_last_test_invalid(), "Expected invalid test result"

        self.logging.info(
            '*** Test Complete: Covid Antigen/RSV simulated test - fluid does not reach Zone B before timeout.')
