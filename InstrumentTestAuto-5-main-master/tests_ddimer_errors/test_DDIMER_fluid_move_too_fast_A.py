"""
Test for D-Dimer assay fluid detected too fast at Zone A.

This test verifies that the instrument displays an error and aborts the test
if sample arrival is detected at Zone A for all channels faster than 4.196 seconds
after commencing the bladder drive.

Reference: S-RD-DOUT-00141 D-dimer Assay Proc Spec.
"""

from __future__ import absolute_import
from framework.assay_general.constants import ANIM_MIN_WAIT, PLASMA_FILTER
from framework.immuno.base_test_ddimer import BaseTestDDimer
from framework.immuno.immuno_constants import FMOV_ALL_BLADDERS_TARGET_TWO, FLUID_POSITION_2, FMOV_FLUID_CHANNEL_MOVE_FAIL

MIN_FLUID_MOVEMENT_WAIT = 4.1

class TestDDimerFluidDetectedTooFastZoneA(BaseTestDDimer):

    def _simulate_fluid_mov_too_fast_in_channels_to_target_A(self):
        """
          Simulates fluid moving too quickly to Zone A.

          This method waits for bladder movement to target two, then pauses for a
          minimal duration before simulating rapid fluid progression to position two,
          triggering an intentional "fluid detected too fast" error.
          """
        self.wait_for_serial_output(
            FMOV_ALL_BLADDERS_TARGET_TWO,
            timeout=30,
            test_step=True)

        self.sleep(MIN_FLUID_MOVEMENT_WAIT)

        # Simulate movement to target position two - Fluid is at first contact.
        self._move_fluid_in_all_channels_to_position(FLUID_POSITION_2)
    
        
    def ddimer_setup_fluid_move_too_fast_zone_A(self):
        """
        Sets up D-Dimer test to simulate fluid moving too fast to Zone A.

        This method configures the D-Dimer environment, performs wet OHCT
        measurements, and then executes a sequence designed to cause a "fluid
        detected too fast" error in Zone A.

        Returns:
            bool: True if the error due to fast fluid movement is detected, False otherwise.
        """
        
        self.ddimer_setup_with_patient_details_no_fluid_move()
        
        self._perform_wet_ohct_measurements(ohct_filter=PLASMA_FILTER)
        
        self._simulate_fluid_mov_too_fast_in_channels_to_target_A()
        
        result = self.wait_for_serial_output(FMOV_FLUID_CHANNEL_MOVE_FAIL,
                                             timeout=30,
                                             test_step=False)
        
        return result
    
        
    def test_DDimer_fluid_detected_too_fast_in_channel_zone_A(self):
        """
        Validates instrument behavior when fluid is detected too fast at Zone A.

        This test simulates the D-Dimer process, ensuring the instrument throws
        an error and aborts the test if fluid arrives at Zone A faster than
        the specified time.

        Raises:
            AssertionError: If the expected error isn't detected, or if the
                            test result isn't marked as invalid.
        """
        
        self.logging.info(
            '*** Test Start: D-Dimer simulated system test - fluid reaches Zone A too fast.')
        
        verdict = self.ddimer_setup_fluid_move_too_fast_zone_A()

        self.sleep(ANIM_MIN_WAIT)
        
        self.clear_error_and_complete_to_end()

        assert verdict, 'FAIL: Error not detected or timeout is incorrect'

        assert self.is_last_test_invalid(), "FAIL: Expected invalid test result"
        
        self.logging.info(
            '*** Test Complete: D-Dimer simulated system tests - fluid reaches Zone A too fast.')



