"""
Test for D-Dimer assay fluid dry check error in Zone B.

This test verifies that the instrument aborts the test and indicates an error
if target fill detect electrodes in Zone B are not dry before bladder actuator movement.

Reference: S-RD-DOUT-00141 D-dimer Assay Proc Spec.
"""

from __future__ import absolute_import
from framework.assay_general.constants import ANIM_MIN_WAIT, PLASMA_FILTER
from framework.immuno.base_test_ddimer import BaseTestDDimer
from framework.immuno.immuno_constants import (FMOV_ALL_BLADDERS_TARGET_THREE, FLUID_POSITION_3,
                                               ERROR_FLUID_DRY_CHECK_FAILED)


class TestDDimerFluidDryCheckErrorZoneB(BaseTestDDimer):

        
    def _simulate_fluid_mov_too_fast_in_channels_to_target_B(self):
        """
               Simulates fluid moving too quickly to Zone B.

               This method waits for bladder movement to target three, then simulates
               rapid fluid progression to position three, triggering an intentional dry check failure.
               """
        self.wait_for_serial_output(
            FMOV_ALL_BLADDERS_TARGET_THREE,
            timeout=120,
            test_step=True)
        
        # Simulate movement to target position three - Fluid is at second contact.
        self._move_fluid_in_all_channels_to_position(FLUID_POSITION_3)
    
        
    def ddimer_setup_trigger_dry_check_error_zone_B(self):
        """
             Sets up D-Dimer test to trigger a dry check error in Zone B.

             This method configures the D-Dimer environment, performs wet OHCT
             measurements, moves fluid to Zone A, and then executes a sequence
             designed to cause a dry check error in Zone B.

             Returns:
                 bool: True if the dry check error is detected, False otherwise.
             """
        
        self.ddimer_setup_with_patient_details_no_fluid_move()
        
        self._perform_wet_ohct_measurements(ohct_filter=PLASMA_FILTER)
        
        self._simulate_fluid_mov_in_channels_to_target_A_ddimer()
        
        self._simulate_fluid_mov_too_fast_in_channels_to_target_B()
        
        result = self.wait_for_serial_output(ERROR_FLUID_DRY_CHECK_FAILED,
                                             timeout=30,
                                             test_step=False)
        
        return result
    
        
    def test_DDimer_dry_check_error_in_channel_zone_B(self):
        """
             Validates instrument behavior when a dry check error occurs at Zone B.

             This test simulates the D-Dimer process, ensuring the instrument
             throws an error and aborts the test if a dry check error is
             triggered in Zone B.

             Raises:
                 AssertionError: If the expected error isn't detected, or if the
                                 test result isn't marked as invalid.
             """

        
        self.logging.info(
            '*** Test Start: D-Dimer simulated system test - Dry Check Error at Zone B.')
        
        verdict = self.ddimer_setup_trigger_dry_check_error_zone_B()

        self.sleep(ANIM_MIN_WAIT)

        self.clear_error_and_complete_to_end()

        assert verdict, 'FAIL: Error not detected.'

        assert self.is_last_test_invalid(), "FAIL: Expected invalid test result"

        self.logging.info(
            '*** Test Complete: D-Dimer simulated system test - Dry Check Error at Zone B.')


