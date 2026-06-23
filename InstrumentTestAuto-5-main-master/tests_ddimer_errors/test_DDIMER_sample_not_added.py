"""
Test for D-DIMER assay - sample not added error.

This test verifies that an error is detected if the sample is not added to the
test strip within the specified timeout period.

Ref: S-RD-DOUT-00141 D-dimer Assay Proc Spec.
"""

from __future__ import absolute_import
from framework.assay_general.constants import SAMPLE_ADDED_TIMEOUT
from framework.immuno.base_test_ddimer import BaseTestDDimer


class TestDDimerSampleNotAdded(BaseTestDDimer):

    
    def test_DDimer_fluid_not_seen_in_channel(self):
        """
               Validate behavior when the sample is not added within the timeout period.

               This test simulates the D-Dimer process, ensuring the instrument throws
               an error and times out if the sample is not added to the test strip within
               the specified time.

               Raises:
                   AssertionError: If the error is not detected or the timeout is incorrect.
               """
        self.logging.info(
            '*** Test Start: D-Dimer simulated shystem test - sample not added.')
        
        self.ddimer_setup_with_patient_user_setup()
        
        self.self_check_before_ddimer()
        
        time_difference = self.get_response_time_for_sample_not_added()

        self.logging.info(f"Timeout is : {time_difference}")
        
        is_on_timeout = False
        
        if SAMPLE_ADDED_TIMEOUT - 1 <= float(time_difference) < SAMPLE_ADDED_TIMEOUT + 1:
            is_on_timeout = True

        self.clear_test_operational_error()
        
        self.complete_to_end(wait_for_test_screen=False, finish_from_test_result=False, open_the_door=False)

        assert is_on_timeout, 'FAIL:  Modal Error 016 not triggered or timeout incorrect.'
        
        self.logging.info('*** Test Complete: D-Dimer simulated system tests - sample not added.')


