"""
Test for D-Dimer assay fluid movement timeout at Zone A.

This test verifies that the instrument displays an error when fluid in channels
is not detected at Zone A within 15 seconds.

Reference: S-RD-DOUT-00141 D-dimer Assay Proc Spec.
"""

from __future__ import absolute_import
from framework.immuno.base_test_ddimer import BaseTestDDimer
from framework.immuno.immuno_constants import FMOV_ALL_BLADDERS_TARGET_TWO
from framework.assay_general.constants import ANIM_MIN_WAIT, PLASMA_FILTER
from framework.page_objects.errors import ok_button_error038

FLUID_MOVE_TIMEOUT_MIN_IN_SECONDS = 15.0
FLUID_MOVE_TIMEOUT_MAX_IN_SECONDS = 16.0


class TestDDimerFluidNotDetectedZoneA(BaseTestDDimer):

        
    def ddimer_setup_no_fluid_move_zone_A(self):
        """
        Set up D-Dimer test without fluid movement to Zone A.

        Simulates the D-Dimer process to the point of fluid movement to Zone A,
        ensuring the system times out and throws an error if fluid is not detected
        within the specified time.

        Returns:
            bool: True if timeout is correctly detected, False otherwise.
        """
        
        self.ddimer_setup_with_patient_details_no_fluid_move()
        
        self._perform_wet_ohct_measurements(ohct_filter=PLASMA_FILTER)
        
        time_difference = self.get_response_time_for_fluid_error_message_038(FMOV_ALL_BLADDERS_TARGET_TWO)

        self.logging.info(f"Timeout is : {time_difference}")
        
        is_on_timeout=False
        
        if FLUID_MOVE_TIMEOUT_MIN_IN_SECONDS <= float(time_difference) < FLUID_MOVE_TIMEOUT_MAX_IN_SECONDS:
            is_on_timeout = True
            
        return is_on_timeout
    
        
    def test_DDimer_fluid_not_seen_in_channel_zone_A(self):
        """
        Validate behavior when fluid is not detected at Zone A within 15 seconds.

        This test simulates the D-Dimer process, ensuring the instrument throws
        an error and times out if fluid is not detected at Zone A within the specified time.

        Raises:
            AssertionError: If the error is not detected, the timeout is incorrect,
                            or the test result is not marked as invalid.
        """
        
        self.logging.info('*** Test Start: D-Dimer simulated system test - fluid does not reach Zone A.')
        
        verdict = self.ddimer_setup_no_fluid_move_zone_A()

        self.sleep(ANIM_MIN_WAIT)
        
        self.clear_error_and_complete_to_end(specific_error_button=ok_button_error038)

        assert verdict, 'FAIL: Error not detected or timeout is incorrect'

        assert self.is_last_test_invalid(), "FAIL: Expected invalid test result"
        
        self.logging.info('*** Test Complete: D-Dimer simulated system tests - fluid does not reach Zone A.')

