"""
This test verifies that the instrument correctly detects and handles a condition
where fluid arrival is detected at Zone A for all channels faster than 1 second
after the bladder drive begins. The test ensures that the instrument raises an
error and aborts the test when this condition is encountered.
"""

from __future__ import absolute_import
from framework.assay_general.constants import ANIM_MIN_WAIT, MIN_FLUID_MOVEMENT_WAIT
from framework.immuno.base_test_covid_antigen_rsv import BaseTestCovidAntiRSV
from framework.immuno.immuno_constants import (FMOV_ALL_BLADDERS_TARGET_TWO, FLUID_POSITION_2,
                                               FMOV_FLUID_CHANNEL_MOVE_FAIL)


class TestCovidAntiRSVFluidDetectedTooFastZoneA(BaseTestCovidAntiRSV):

    def _simulate_fluid_mov_too_fast_in_channels_to_target_A(self):
        self.wait_for_serial_output(
            FMOV_ALL_BLADDERS_TARGET_TWO,
            timeout=30,
            test_step=True)

        self.sleep(MIN_FLUID_MOVEMENT_WAIT)
        # Simulate movement to target position two - Fluid is at first contact.
        self._move_fluid_in_all_channels_to_position(FLUID_POSITION_2)

    def covid_anti_rsv_setup_fluid_move_too_fast_zone_A(self):
        self.covid_antigen_rsv_setup_with_patient_details_no_fluid_move()

        self._simulate_fluid_mov_too_fast_in_channels_to_target_A()

        result = self.wait_for_serial_output(
            FMOV_FLUID_CHANNEL_MOVE_FAIL,
            timeout=30,
            test_step=False,
        )

        return result

    def test_covid_anti_rsv_fluid_detected_too_fast_in_channel_zone_A(self):

        """
           The test simulates a scenario where fluid arrival is detected at Zone A for all channels faster than 1 second 
           after the bladder drive begins. The test ensures that the instrument raises an error and aborts the test

           Simulate the SARS-CoV-2 & RSV assay process with fluid moving to Zone A too quickly. Trigger an error due to fluid 
           detection within 1 second of commencing the bladder drive.
           Verify that the instrument raises the expected error and aborts the test.
          
           The test simulates a condition where fluid fails to reach Zone A too quickly,
           and it verifies that the system handles this by raising an error and aborts the test.
        """

        self.logging.info('*** Test Start: Covid Antigen/RSV simulated smoke test - fluid reaches Zone A too fast.')

        verdict = self.covid_anti_rsv_setup_fluid_move_too_fast_zone_A()

        self.sleep(ANIM_MIN_WAIT)

        self.clear_error_and_complete_to_end()

        assert verdict, 'FAIL: Error not detected or timeout is incorrect'

        assert self.is_last_test_invalid(), "Expected invalid test result"

        self.logging.info('*** Test Complete: Covid Antigen/RSV simulated smoke tests - fluid reaches Zone A too fast.')
