'''
Created on 12 March 2019

@author: TP

'''

from __future__ import absolute_import
from framework.inr.calculations import BaseTestCalculations

from framework.assay_general.constants import WHOLE_BLOOD_FILTER
from framework.inr.inr_constants import (DIGIPOT_VALUES_T100, LOWER_INR_TIMES_T100)

ERROR_LIFT_OFF_NOT_FOUND = "ErrorCode=2509 (ERROR_PT_LIFT_OFF_NOT_FOUND)"


class TestInrT100NotFound(BaseTestCalculations):


    def test_INR_T100(self):
        '''INR Simulated  Test, Verifying correct process when T100 not found.
        This test steps through the INR process to the point of triggering 
        the correct error message when T100 is not found. The error is acknowledged 
        and the instrument completes the test.

        The Test requires an instrumented device and strip.

        The strip detect sample detect and fluid detect points are controlled
        via the Pi breakout, the Strip used has a scanned image of the strip
        for edge detect and a barcode for the read.

        The UI is driven via the console touch command.

        This test could be read as::

            Given the UUT is ready to measure INR 
            When a sample is applied
            When the door is closed 
            When the fluid detects are triggered 
            When a suitable illumination profile is given
            That ensures T100 is not found
            Then the instrument will not find a clot time
            but will record up to 1700 scans
            and abort test with error message 2509

        .. note:: This test does not validate the actual result it merely
                  registers that a result was returned.

        '''

        self.logging.info(
            '*** Test Start: Verify T100 is not found')
       
        self.inr_setup_no_patient()

        verdict = self.run_inr_sequence_with_ohct(
            DIGIPOT_VALUES_T100, LOWER_INR_TIMES_T100, WHOLE_BLOOD_FILTER)
        
        self.wait_for_serial_output(
                        ERROR_LIFT_OFF_NOT_FOUND,
                        timeout=50
                        )
        
        self.clear_error_and_complete_to_end()

        assert not verdict, 'INR generated a result'

        self.sleep(15)
        
        result = self.verify_T100_not_found()
        
        assert result, 'FAIL: T100 was found or calculations do not match'
        
        self.logging.info(
            '*** Test Complete: Verify T100 is not found')
