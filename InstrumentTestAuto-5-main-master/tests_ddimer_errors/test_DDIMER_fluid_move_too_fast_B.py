"""
Test for D-Dimer assay fluid detected too fast at Zone B.

This test verifies that the instrument displays an error and aborts the test
if sample arrival is detected at Zone B for all channels faster than 2.5 seconds
after commencing the bladder drive.

Reference: S-RD-DOUT-00141 D-dimer Assay Proc Spec.
"""

from __future__ import absolute_import
from framework.assay_general.constants import ANIM_MIN_WAIT, PLASMA_FILTER
from framework.immuno.base_test_ddimer import BaseTestDDimer
from framework.immuno.immuno_constants import (FMOV_ALL_BLADDERS_TARGET_THREE, FLUID_POSITION_3,
                                               FMOV_FLUID_CHANNEL_MOVE_FAIL)

MIN_FLUID_MOVEMENT_WAIT = 2.5


class TestDDimerFluidDetectedTooFastZoneB(BaseTestDDimer):

    def _simulate_fluid_mov_too_fast_in_channels_to_target_B(self):
        """
        Simulates fluid moving too quickly to Zone B.

        This method waits for bladder movement to target three, then pauses for a
        minimal duration before simulating rapid fluid progression to position three,
        triggering an intentional "fluid detected too fast" error.
        """
        self.wait_for_serial_output(
            FMOV_ALL_BLADDERS_TARGET_THREE,
            timeout=30,
            test_step=True)

        # Min_fluid_movement_wait overwritten due to Zone B min fill timeout increase to 2.643s in R7
        self.sleep(MIN_FLUID_MOVEMENT_WAIT)

        # Simulate movement to target position two - Fluid is at first contact.
        self._move_fluid_in_all_channels_to_position(FLUID_POSITION_3)
    
        
    def ddimer_setup_fluid_move_too_fast_zone_B(self):
        """
            Validates instrument behavior when fluid is detected too fast at Zone B.

            This test simulates the D-Dimer process, ensuring the instrument throws
            an error and aborts the test if fluid arrives at Zone B faster than
            the specified time.

            Raises:
                AssertionError: If the expected error isn't detected, or if the
                                test result isn't marked as invalid.
            """
        
        self.ddimer_setup_with_patient_details_no_fluid_move()
        
        self._perform_wet_ohct_measurements(ohct_filter=PLASMA_FILTER)
        
        self._simulate_fluid_mov_in_channels_to_target_A_ddimer()
        
        self._simulate_fluid_mov_too_fast_in_channels_to_target_B()
        
        result = self.wait_for_serial_output(FMOV_FLUID_CHANNEL_MOVE_FAIL,
                                             timeout=30,
                                             test_step=False)
        
        return result
    
        
    def test_DDimer_fluid_detected_too_fast_in_channel_zone_B(self):
        """DDIMER simulated system test: Fluid detected too fast at Zone B.

               This test steps through the DDIMER process to the point of
               the instrument moving the fluid to Zone B too fast.

               Test Controls:
                   - The strip detect, sample detect, and fluid detect points are controlled via the Pi breakout.
                   - The strip used has a scanned image for edge detect and a barcode for reading.
                   - The UI is driven via console touch commands.

               Test Scenario:
                   Given the UUT is ready to measure D-Dimer
                   When the fluid reaches Zone B too fast within 1 second
                   Then the instrument throws an error and aborts the test.

               .. note:: This test does not validate the actual assay result; it merely registers that the correct error was detected.

               """
        
        self.logging.info(
            '*** Test Start: D-Dimer simulated system test - fluid reaches Zone B too fast.')
        
        verdict = self.ddimer_setup_fluid_move_too_fast_zone_B()

        self.sleep(ANIM_MIN_WAIT)
        
        self.clear_error_and_complete_to_end()

        assert verdict, 'FAIL: Error not detected or timeout is incorrect'

        assert self.is_last_test_invalid(), "FAIL: Expected invalid test result"

        self.logging.info(
            '*** Test Complete: D-Dimer simulated system tests - fluid reaches Zone B too fast.')



