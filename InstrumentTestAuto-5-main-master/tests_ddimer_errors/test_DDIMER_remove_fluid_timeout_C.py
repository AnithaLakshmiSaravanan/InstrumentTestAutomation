"""
Test for D-Dimer assay fluid removal timeout from Zone C.

This test verifies that the instrument aborts the test and indicates an error
if sample removal from Zone C for all channels is not detected within 100 seconds
of commencing the bladder drive.

Reference: S-RD-DOUT-00141 D-dimer Assay Proc Spec.
"""

from __future__ import absolute_import
from framework.assay_general.constants import ANIM_MIN_WAIT
from framework.immuno.base_test_ddimer import BaseTestDDimer
from framework.immuno.immuno_constants import (FMOV_ALL_BLADDERS_TARGET_THREE, SPSC_COMMAND_ACCEPTED,
                                               ERROR, MAG_COMMAND_ACCEPTED, QOS_COMMAND)
from framework.assay_general.constants import PLASMA_FILTER

FLUID_MOVE_TIMEOUT_MIN_IN_SECONDS = 100.0
FLUID_MOVE_TIMEOUT_MAX_IN_SECONDS = 101.0

class TestDDimerFluidNotRemovedZoneC(BaseTestDDimer):

        
    def run_ddimer_sequence_fluid_not_removed_zone_C(self):
        """
         Runs the D-Dimer sequence to simulate fluid removal failure from Zone C.

         This test executes the D-Dimer assay through specific steps, including
         simulating fluid movement to Zone C, and measures the time until an
         error is detected, indicating fluid was not removed within the timeout.

         Returns:
             bool: True if the fluid removal timeout error is detected within the expected range, False otherwise.
         """

        self.wait_for_serial_output(SPSC_COMMAND_ACCEPTED,
                                    timeout=240,
                                    error_condition=ERROR)

        self.wait_for_serial_output(QOS_COMMAND,
                                    test_step=False,
                                    timeout=60)

        self._simulate_fluid_mov_in_channels_to_target_C()

        self.wait_for_serial_output(MAG_COMMAND_ACCEPTED,
                                    test_step=False,
                                    timeout=90)

        time_difference = self.get_response_time_for_fluid_error_message_038(FMOV_ALL_BLADDERS_TARGET_THREE)

        self.logging.info(f"Timeout is : {time_difference}")

        is_on_timeout=False

        if FLUID_MOVE_TIMEOUT_MIN_IN_SECONDS <= float(time_difference) < FLUID_MOVE_TIMEOUT_MAX_IN_SECONDS:
            is_on_timeout = True

        return is_on_timeout


    def test_DDimer_fluid_not_removed_from_zone_C(self):
        """
        Validates instrument behavior when fluid is not removed from Zone C within 100 seconds.

        This test simulates the D-Dimer process, ensuring the instrument throws
        an error and times out if fluid removal from Zone C is not detected
        within the specified time.

        Raises:
            AssertionError: If the error is not detected, the timeout is incorrect,
                            or the test result is not marked as invalid.
        """
        
        self.logging.info(
            '*** Test Start: D-Dimer simulated system test - fluid not removed at Zone C.')
        
        self.ddimer_setup_no_patient_details(ohct_filter=PLASMA_FILTER)
        
        verdict = self.run_ddimer_sequence_fluid_not_removed_zone_C()

        self.sleep(ANIM_MIN_WAIT)
        
        self.clear_error_and_complete_to_end()

        assert verdict, 'FAIL: Error not detected or timeout is incorrect'

        assert self.is_last_test_invalid(), "FAIL: Expected invalid test result"
        
        self.logging.info(
            '*** Test Complete: D-DImer simulated system tests - fluid not removed at Zone C.')


