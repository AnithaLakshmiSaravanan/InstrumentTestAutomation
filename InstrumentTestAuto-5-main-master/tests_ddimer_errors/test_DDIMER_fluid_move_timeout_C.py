"""
Test for D-Dimer assay fluid movement timeout at Zone C.

This test verifies that the instrument displays an error when fluid in channels
is not detected at Zone C within 15 seconds.

Reference: S-RD-DOUT-00141 D-dimer Assay Proc Spec.
"""


from __future__ import absolute_import
from framework.assay_general.constants import ANIM_MIN_WAIT
from framework.immuno.base_test_ddimer import BaseTestDDimer
from framework.immuno.immuno_constants import (FMOV_ALL_BLADDERS_TARGET_FOUR, FMIX_COMMAND_INDICATOR,
                                               SPSC_COMMAND_ACCEPTED, ERROR, QOS_COMMAND)
from framework.page_objects.errors import ok_button_error038

FLUID_MOVE_TIMEOUT_MIN_IN_SECONDS = 15.0
FLUID_MOVE_TIMEOUT_MAX_IN_SECONDS = 16.0


class TestDDimerFluidNotDetectedZoneC(BaseTestDDimer):

        
    def run_ddimer_sequence_no_fluid_move_zone_C(self):
        """
        Runs the D-Dimer sequence to simulate fluid movement failure to Zone C.

        This method guides the D-Dimer assay through specific steps, then measures
        the time until an error is detected, indicating that fluid was not seen
        in Zone C within the specified timeout.

        Returns:
            bool: True if the fluid movement timeout error is detected within the expected range, False otherwise.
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
        
        time_difference = self.get_response_time_for_fluid_error_message_038(FMOV_ALL_BLADDERS_TARGET_FOUR)

        self.logging.info(f"Timeout is : {time_difference}")
        
        is_on_timeout = False
        
        if FLUID_MOVE_TIMEOUT_MIN_IN_SECONDS <= float(time_difference) < FLUID_MOVE_TIMEOUT_MAX_IN_SECONDS:
            is_on_timeout = True
            
        return is_on_timeout
    
        
    def test_DDimer_fluid_not_seen_in_channel_zone_C(self):
        """
        Validate behavior when fluid is not detected at Zone C within 15 seconds.

        This test simulates the D-Dimer process, ensuring the instrument throws
        an error (ERROR 038) and times out if fluid is not detected at Zone C
        within the specified time.

        Raises:
            AssertionError: If the error is not detected, the timeout is incorrect,
                            or the test result is not marked as invalid.
        """
        self.logging.info(
            '*** Test Start: D-Dimer simulated system test - fluid does not reach Zone C.')
        
        self.ddimer_setup_no_patient_details()
        
        verdict = self.run_ddimer_sequence_no_fluid_move_zone_C()

        self.sleep(ANIM_MIN_WAIT)
        
        self.clear_error_and_complete_to_end(specific_error_button=ok_button_error038)

        assert verdict, 'FAIL: Error not detected or timeout is incorrect'

        assert self.is_last_test_invalid(), "FAIL: Expected invalid test result"

        self.logging.info('*** Test Complete: D-DImer simulated system tests - fluid does not reach Zone C.')

