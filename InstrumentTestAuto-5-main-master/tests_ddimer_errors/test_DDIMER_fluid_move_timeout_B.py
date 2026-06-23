"""
Test for D-Dimer assay fluid movement timeout at Zone B.

This test verifies that the instrument displays an error when fluid in channels
is not detected at Zone B within 15 seconds.

Reference: S-RD-DOUT-00141 D-dimer Assay Proc Spec.
"""

from __future__ import absolute_import
from framework.immuno.base_test_ddimer import BaseTestDDimer
from framework.immuno.immuno_constants import FMOV_ALL_BLADDERS_TARGET_THREE
from framework.assay_general.constants import PLASMA_FILTER, ANIM_MIN_WAIT
from framework.page_objects.errors import ok_button_error038

FLUID_MOVE_TIMEOUT_MIN_IN_SECONDS = 15.0
FLUID_MOVE_TIMEOUT_MAX_IN_SECONDS = 16.0


class TestDDimerFluidNotDetectedZoneB(BaseTestDDimer):

        
    def ddimer_setup_no_fluid_move_zone_B(self):
        """
        Sets up D-Dimer test without fluid movement to Zone B.

        This method configures the D-Dimer environment, performs wet OHCT
        measurements, moves fluid to Zone A, and then simulates a failure
        to detect fluid in Zone B within the specified timeout.

        Returns:
            bool: True if the fluid movement timeout error is detected within
                  the expected range, False otherwise.
        """
        
        self.ddimer_setup_with_patient_details_no_fluid_move()
        
        self._perform_wet_ohct_measurements(ohct_filter=PLASMA_FILTER)
        
        self._simulate_fluid_mov_in_channels_to_target_A_ddimer()
        
        time_difference = self.get_response_time_for_fluid_error_message_038(FMOV_ALL_BLADDERS_TARGET_THREE)

        self.logging.info(f"Timeout is : {time_difference}")
        
        is_on_timeout=False
        
        if FLUID_MOVE_TIMEOUT_MIN_IN_SECONDS <= float(time_difference) < FLUID_MOVE_TIMEOUT_MAX_IN_SECONDS:
            is_on_timeout = True
            
        return is_on_timeout
    
        
    def test_DDimer_fluid_not_seen_in_channel_zone_B(self):
        """
        Validate behavior when fluid is not detected at Zone B within 15 seconds.

        This test simulates the D-Dimer process, ensuring the instrument throws
        an error (ERROR 038) and times out if fluid is not detected at Zone B
        within the specified time.

        Raises:
            AssertionError: If the error is not detected, the timeout is incorrect,
                            or the test result is not marked as invalid.
        """
        
        self.logging.info(
            '*** Test Start: D-Dimer simulated system test - fluid does not reach Zone B.')
        
        verdict = self.ddimer_setup_no_fluid_move_zone_B()

        self.sleep(ANIM_MIN_WAIT)
        
        self.clear_error_and_complete_to_end(specific_error_button=ok_button_error038)

        assert verdict, 'FAIL: Error not detected or timeout is incorrect'

        assert self.is_last_test_invalid(), "FAIL: Expected invalid test result"
        
        self.logging.info('*** Test Complete: D-Dimer simulated system tests - fluid does not reach Zone B.')

