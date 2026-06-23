"""
This test verifies that the instrument displays an error and aborts
the test if the arrival of sample is detected at Zone C for all
channels faster than 3.5 seconds after starting the bladder drive.
"""
from __future__ import absolute_import
import time

from framework.assay_general.constants import ANIM_MIN_WAIT, MIN_FLUID_MOVEMENT_WAIT
from framework.immuno.base_test_covid_antigen_ultra_pooled import BaseTestCovidAntiUltraPooled
from framework.immuno.immuno_constants import (FMOV_FLUID_CHANNEL_MOVE_FAIL, FMOV_BLADDER_EIGHT_TARGET_FOUR,
                                               FLUID_POSITION_4, SPSC_COMMAND_ACCEPTED, ERROR, FLUID_POSITION_3,
                                               FMOV_BLADDER_EIGHT_TARGET_THREE)

MIN_TIMEOUT_SECS = 3.5


class TestCovidAntiUltraPooledFluidDetectedTooFastZoneC(BaseTestCovidAntiUltraPooled):

    def _simulate_fluid_mov_too_fast_in_channel_to_target_C(self):
        """
        Simulate the fluid reaching Zone C too quickly.
        """
        self.wait_for_serial_output(
            FMOV_BLADDER_EIGHT_TARGET_FOUR,
            timeout=30,
            test_step=True)

        self.sleep(MIN_FLUID_MOVEMENT_WAIT)

        # Simulate movement to target position four
        self._move_fluid_in_all_channels_to_position(FLUID_POSITION_4)

    def covid_antigen_ultra_setup_fluid_move_too_fast_zone_C(self):
        """
         Setup function to initialize the scenario where fluid moves too quickly to Zone C.
        """
        self.covid_antigen_ultra_pooled_setup_with_patient_details()

        self._simulate_fluid_mov_in_channel_to_position_ultra(channel=4,
                                                              target_position=FLUID_POSITION_3,
                                                              wait_for_value=FMOV_BLADDER_EIGHT_TARGET_THREE)

        self.wait_for_serial_output(SPSC_COMMAND_ACCEPTED,
                                    timeout=240,
                                    error_condition=ERROR,
                                    test_step=True)

        self.wait_for_serial_output("DELAY 10000",
                                    timeout=240,
                                    error_condition=ERROR,
                                    test_step=True)

        self._simulate_fluid_mov_too_fast_in_channel_to_target_C()

        fluid_arrival_time = time.time()

        result = self.wait_for_serial_output(
            FMOV_FLUID_CHANNEL_MOVE_FAIL,
            timeout=30,
            test_step=False,
        )

        fluid_move_error_time = time.time()

        time_taken_for_error = fluid_move_error_time - fluid_arrival_time

        return result, time_taken_for_error

    def test_covid_antigen_ultra_fluid_detected_too_fast_in_channel_zone_C(self):
        """
        This test verifies that the instrument displays an error and aborts the test if the arrival of sample is
        detected at Zone C for all channels faster than 3.5 seconds after starting the bladder drive.
        """

        self.logging.info(
            '*** Test Start: Covid antigen ultra pooled simulated smoke test - fluid reaches Zone C too fast.')

        verdict, time_taken_for_error = self.covid_antigen_ultra_setup_fluid_move_too_fast_zone_C()

        self.sleep(ANIM_MIN_WAIT)

        self.clear_error_and_complete_to_end()

        assert verdict, 'FAIL: Error not detected or timeout is incorrect'

        assert self.is_last_test_invalid(), "FAIL: Expected invalid test result"

        assert time_taken_for_error < MIN_TIMEOUT_SECS, "FAIL: timeout is incorrect, actual time_out is {}".format(
            time_taken_for_error)

        self.logging.info(
            '*** Test Complete: Covid antigen ultra pooled simulated smoke tests - fluid reaches Zone C too fast.')
