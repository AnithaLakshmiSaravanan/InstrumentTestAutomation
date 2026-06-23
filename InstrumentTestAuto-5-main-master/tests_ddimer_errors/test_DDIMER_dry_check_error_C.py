"""
Test for D-Dimer assay fluid dry check error in Zone C.

This test verifies that the instrument aborts the test and indicates an error
if target fill detect electrodes in Zone C are not dry before bladder actuator movement.

Reference: S-RD-DOUT-00141 D-dimer Assay Proc Spec.
"""

from __future__ import absolute_import
from framework.assay_general.constants import ANIM_MIN_WAIT, DELAY_INDICATOR
from framework.immuno.base_test_ddimer import BaseTestDDimer
from framework.immuno.immuno_constants import (FLUID_POSITION_4, ERROR,
                                               FMIX_COMMAND_INDICATOR, SPSC_COMMAND_ACCEPTED, QOS_COMMAND,
                                               ERROR_FLUID_DRY_CHECK_FAILED)
from framework.test.test import BaseTestCase


class TestDDimerFluidDryCheckErrorZoneC(BaseTestDDimer):


    def run_ddimer_sequence_trigger_dry_check_error_zone_C(self):
        """
        Runs the D-Dimer sequence to trigger a dry check error in Zone C.

        This method guides the D-Dimer assay through specific steps, intentionally
        simulating fluid movement too fast to position four, which leads to a
        dry check error in Zone C.

        Returns:
            bool: True if the dry check error is detected, False otherwise.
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
        
        BaseTestCase.last_serial_data = None
        self.wait_for_serial_output(
            DELAY_INDICATOR,
            timeout=30,
            test_step=True)
        
        # Simulate movement to target position four - Fluid is at third contact.
        return self._move_fluid_in_all_channels_to_position (FLUID_POSITION_4, wait_for=ERROR_FLUID_DRY_CHECK_FAILED)
    
        
    def test_DDimer_dry_check_error_in_channel_zone_C(self):
        """
        Validates instrument behavior when a dry check error occurs at Zone C.

        This test simulates the D-Dimer process, ensuring the instrument
        throws an error and aborts the test if a dry check error is
        triggered in Zone C.

        Raises:
            AssertionError: If the expected error isn't detected, or if the
                            test result isn't marked as invalid.
        """

        
        self.logging.info(
            '*** Test Start: D-Dimer simulated system test - Dry Check Error at Zone C.')
        
        self.ddimer_setup_no_patient_details()
        
        verdict = self.run_ddimer_sequence_trigger_dry_check_error_zone_C()

        self.sleep(ANIM_MIN_WAIT)
        
        self.clear_error_and_complete_to_end()

        assert verdict, 'FAIL: Error not detected.'

        assert self.is_last_test_invalid(), "FAIL: Expected invalid test result"

        self.logging.info(
            '*** Test Complete: D-Dimer simulated system test - Dry Check Error at Zone C.')


