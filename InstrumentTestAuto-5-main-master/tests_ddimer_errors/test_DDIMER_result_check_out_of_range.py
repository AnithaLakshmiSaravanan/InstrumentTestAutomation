"""
Test for D-Dimer assay result outside threshold check limit.

This test verifies that the instrument displays an error and aborts the test
when the final signal from all channels is outside the threshold check limit
specified in the lot file for the D-Dimer assay.
Ref: S-RD-DOUT-00141 D-dimer Assay Proc Spec.

"""

from __future__ import absolute_import
from framework.immuno.base_test_ddimer import BaseTestDDimer
from framework.immuno.immuno_constants import SPSC_COMMAND_ACCEPTED, ERROR, QOS_COMMAND, ERROR_THRESH_CHECK_FAILED
from framework.assay_general.constants import ANIM_MIN_WAIT, WHOLE_BLOOD_FILTER


class TestDDimerResultOutOfThresholdRange(BaseTestDDimer):

        
    def run_ddimer_sequence_signal_out_of_threshold_range(self):
        """
        Execute D-Dimer sequence with signals out of threshold range.

        Simulates the D-Dimer process, ensuring the instrument throws an error
        if the final signal from all channels is outside the specified threshold.

        Returns:
            bool: True if the error is detected, False otherwise.
        """

        self.wait_for_serial_output(SPSC_COMMAND_ACCEPTED,
                                    timeout=240,
                                    error_condition=ERROR)
        
        self._turn_on_sample_leds()
        
        self.wait_for_serial_output(QOS_COMMAND,
                                    test_step=False,
                                    timeout=60)
        
        result = self.wait_for_serial_output(ERROR_THRESH_CHECK_FAILED,
                                             test_step=False,
                                             timeout=30)
        
        return result
    
        
    def test_DDimer_result_out_of_threshold_range(self):
        """
               Validate behavior when D-Dimer signals are out of threshold range.

               This test simulates the D-Dimer process, ensuring the instrument throws
               an error and aborts the test if the final signals are outside the specified threshold.

               Raises:
                   AssertionError: If the error is not detected, the timeout is incorrect,
                                   or the test result is not marked as invalid.
               """
        
        self.logging.info(
            '*** Test Start: D-Dimer simulated system test - Verifying DDAP 080 - 083.')
        
        self.ddimer_setup_no_patient_details(sample='Capillary', ohct_filter=WHOLE_BLOOD_FILTER)
        
        verdict = self.run_ddimer_sequence_signal_out_of_threshold_range()

        self.sleep(ANIM_MIN_WAIT)
        
        self.clear_error_and_complete_to_end()

        assert verdict, 'FAIL: Error not detected or timeout is incorrect'

        assert self.is_last_test_invalid(), "FAIL: Expected invalid test result"
        
        self.logging.info(
            '*** Test Complete: D-DImer simulated system tests - Verifying DDAP 080 - 083.')


