'''
Created on 23 Jan 2019

@author: TP

'''

from __future__ import absolute_import
from framework.assay_general.constants import WHOLE_BLOOD_FILTER
from framework.inr.calculations import BaseTestCalculations
from framework.inr.inr_constants import (DIGIPOT_VALUES_T17000, LOWER_INR_TIMES_T17000)


class TestInrT17000NotFound(BaseTestCalculations):

    def test_inr_t17000_not_found(self):
        ''' Verifying INRP 094
        This test steps through the INR process to the point of getting 
        a result on screen and verifies that if clot time is found
        the instrument records up till 30s after T100 if T17000 is not found.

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
            Then clot time is found and instrument will
            record up till 30s after T100 if T17000 is not found
            
        .. note:: This test does not validate the actual result it merely
                  registers that a result was returned.

        '''

        self.logging.info(
            '*** Test Start: Verify instrument records up to 30s if T17000 is not found after T100.')
       
        self.inr_setup_no_patient()

        verdict = self.run_inr_sequence_with_ohct(
            DIGIPOT_VALUES_T17000, LOWER_INR_TIMES_T17000, WHOLE_BLOOD_FILTER)

        self.complete_to_end()

        assert verdict, 'INR failed to generate result'

        self.sleep(5)
        
        result = self.verify_T17000(clotTime_only = False)
        
        assert result, 'FAIL: Instrument did not record up to 30s after it was not found.'   
        
        self.logging.info(
            '*** Test Complete: Verify instrument records up to 30s if T17000 is not found after T100.')
