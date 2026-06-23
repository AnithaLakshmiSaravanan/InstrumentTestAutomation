"""
Test for D-Dimer assay fluid dry check error in Zone A.

This test verifies that the instrument aborts the test and indicates an error
if target fill detect electrodes in Zone A are not dry before bladder actuator movement.

Reference: S-RD-DOUT-00141 D-dimer Assay Proc Spec.
"""

from __future__ import absolute_import
from framework.assay_general.constants import ANIM_MIN_WAIT, PLASMA_FILTER
from framework.immuno.base_test_ddimer import BaseTestDDimer
from framework.immuno.immuno_constants import FMOV_ALL_BLADDERS_TARGET_TWO, FLUID_POSITION_2, \
    FMOV_FLUID_CHANNEL_MOVE_FAIL


class TestDDimerFluidDryCheckErrorZoneA(BaseTestDDimer):

    def _simulate_fluid_mov_too_fast_in_channels_to_target_A(self):
        """
          Simulates fluid movement being too fast to Zone A.

          This method simulates rapid fluid movement to target Zone A,
          specifically to position two where the first contact occurs,
          after bladders have moved to target two.
          """
        self.wait_for_serial_output(
            FMOV_ALL_BLADDERS_TARGET_TWO,
            timeout=200,
            test_step=True)
        
        # Simulate movement to target position two - Fluid is at first contact.
        self._move_fluid_in_all_channels_to_position(FLUID_POSITION_2)
    
        
    def ddimer_setup_trigger_dry_check_error_zone_A(self):
        """
               Sets up D-Dimer test to trigger a dry check error in Zone A.

               This method initializes the D-Dimer environment, performs wet OHCT
               measurements, and then executes a sequence designed to cause a dry
               check error in Zone A.

               Returns:
                   bool: True if the dry check error is detected, False otherwise.
               """
        
        self.ddimer_setup_with_patient_details_no_fluid_move()
        
        self._perform_wet_ohct_measurements(ohct_filter=PLASMA_FILTER)
        
        self._simulate_fluid_mov_too_fast_in_channels_to_target_A()
        
        result = self.wait_for_serial_output(FMOV_FLUID_CHANNEL_MOVE_FAIL,
                                             timeout=100,
                                             test_step=False)
        
        return result
    
        
    def test_DDimer_dry_check_error_in_channel_zone_A(self):
        """
        Validates instrument behavior when a dry check error occurs at Zone A.

        This test simulates the D-Dimer process, ensuring the instrument
        throws an error and aborts the test if a dry check error is
        triggered in Zone A.

        Raises:
            AssertionError: If the expected error isn't detected, or if the
                            test result isn't marked as invalid.
        """

        
        self.logging.info(
            '*** Test Start: D-Dimer simulated system test - Dry Check Error at Zone A.')
        
        verdict = self.ddimer_setup_trigger_dry_check_error_zone_A()

        self.sleep(ANIM_MIN_WAIT)

        self.clear_error_and_complete_to_end()

        assert verdict, 'FAIL: Error not detected.'

        assert self.is_last_test_invalid(), "FAIL: Expected invalid test result"
        
        self.logging.info(
            '*** Test Complete: D-Dimer simulated system test - Dry Check Error at Zone A.')


