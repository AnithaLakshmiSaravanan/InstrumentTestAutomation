"""
Test for D-Dimer assay fluid detected too fast at Zone C.

This test verifies that the instrument displays an error and aborts the test
if sample arrival is detected at Zone C for all channels faster than 2.5 seconds
after commencing the bladder drive.

Reference: S-RD-DOUT-00141 D-dimer Assay Proc Spec.
"""

from __future__ import absolute_import
from framework.assay_general.constants import ANIM_MIN_WAIT
from framework.immuno.base_test_ddimer import BaseTestDDimer
from framework.immuno.immuno_constants import (FMOV_ALL_BLADDERS_TARGET_FOUR, FLUID_POSITION_4, ERROR,
                                               FMIX_COMMAND_INDICATOR, SPSC_COMMAND_ACCEPTED,
                                               QOS_COMMAND, FMOV_FLUID_CHANNEL_MOVE_FAIL)

MIN_FLUID_MOVEMENT_WAIT = 2.5


class TestDDimerFluidDetectedTooFastZoneC(BaseTestDDimer):

        
    def _simulate_fluid_mov_too_fast_in_channels_to_target_C(self):
        """
         Sets up D-Dimer test to simulate fluid moving too fast to Zone C.

         This method configures the D-Dimer environment, performs wet OHCT
         measurements, and then executes a sequence designed to cause a "fluid
         detected too fast" error in Zone C.

         Returns:
             bool: True if the error due to fast fluid movement is detected, False otherwise.
         """
        self.wait_for_serial_output(
            FMOV_ALL_BLADDERS_TARGET_FOUR,
            timeout=30,
            test_step=True)

        # Min_fluid_movement_wait overwritten due to Zone C min fill timeout increase to 2.653s in R7

        self.sleep(MIN_FLUID_MOVEMENT_WAIT)

        # Simulate movement to target position two - Fluid is at first contact.
        self._move_fluid_in_all_channels_to_position(FLUID_POSITION_4)
    
        
    def run_ddimer_sequence_fluid_move_too_fast_zone_C(self):
        """
            Validates instrument behavior when fluid is detected too fast at Zone C.

            This test simulates the D-Dimer process, ensuring the instrument throws
            an error and aborts the test if fluid arrives at Zone C faster than
            the specified time.

            Raises:
                AssertionError: If the expected error isn't detected, or if the
                                test result isn't marked as invalid.
            """
        
        self.wait_for_serial_output(SPSC_COMMAND_ACCEPTED,
                                    timeout=240,
                                    error_condition=ERROR)
        
        self.wait_for_serial_output(QOS_COMMAND,
                                    test_step=False,
                                    timeout=60)
        
        self.wait_for_serial_output(
            FMIX_COMMAND_INDICATOR,
            timeout=120,
            test_step=True)

        self._simulate_fluid_mov_too_fast_in_channels_to_target_C()
        
        result = self.wait_for_serial_output(
            FMOV_FLUID_CHANNEL_MOVE_FAIL,
            timeout=30,
            test_step=False,
        )
        
        return result
    
        
    def test_DDimer_fluid_detected_too_fast_in_channel_zone_C(self):
        """ DDIMER simulated system test: Fluid detected too fast at Zone C.

               This test steps through the DDIMER process to the point of
               the instrument moving the fluid to Zone C too fast.


               Test Controls:
                   - The strip detect, sample detect, and fluid detect points are controlled via the Pi breakout.
                   - The strip used has a scanned image for edge detect and a barcode for reading.
                   - The UI is driven via console touch commands.

               Test Scenario:
                   Given the UUT is ready to measure D-Dimer
                   When the fluid reaches Zone C too fast within 1 second
                   Then the instrument throws an error and aborts the test.

               .. note:: This test does not validate the actual assay result; it merely registers that the correct error was detected.

               """
        
        self.logging.info('*** Test Start: D-Dimer simulated system test - fluid reaches Zone C too fast.')
        
        self.ddimer_setup_no_patient_details()
        
        verdict = self.run_ddimer_sequence_fluid_move_too_fast_zone_C()

        self.sleep(ANIM_MIN_WAIT)
        
        self.clear_error_and_complete_to_end()

        assert verdict, 'FAIL: Error not detected or timeout is incorrect'

        assert self.is_last_test_invalid(), "FAIL: Expected invalid test result"
        
        self.logging.info('*** Test Complete: D-Dimer simulated system tests - fluid reaches Zone C too fast.')

