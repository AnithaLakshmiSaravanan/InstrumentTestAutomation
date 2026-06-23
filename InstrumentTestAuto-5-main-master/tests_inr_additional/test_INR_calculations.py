'''
Created on 3 Jan 2019

@author: tp

'''

from __future__ import absolute_import
from framework.assay_general.constants import WHOLE_BLOOD_FILTER
from framework.inr.inr_constants import (DIGIPOT_VALUES, LOWER_INR_TIMES)
from framework.inr.calculations import BaseTestCalculations


class TestCT(BaseTestCalculations):

    
    def test_INR_assay_calculations_verifications(self):
        '''INR Simulated Smoke Test, Verifying Clot Time calculations
        This test steps through the INR process to the point of getting 
        a result on screen and verifies if the calculations of the clot time and INR are correct

        The Test requires an instrumented device and strip.

        The strip detect sample detect and fluid detect points are conterolled
        via the Pi breakout, the Strip used has a scanned image of the strip
        for edge detect and a barcode for the read.

        The UI is driven via the console touch command.

        This test could be read as::

            Given the UUT is ready to measure INR 
            When a sample is applied
            When the door is closed 
            When the fluid detects are triggered 
            When a suitable illumination profile is given
            Then a correct INR result is displayed
            and the results match the calculated clot time/INR value

        .. note:: This test does not validate the actual result it merely
                  registers that a result was returned.

        '''

        self.logging.info(
            '*** Test Start: Downloading .MES file, parsing it after INR test and verify clot time and INR calculations')
       
        self.inr_setup_no_patient()

        verdict = self.run_inr_sequence_with_ohct(
            DIGIPOT_VALUES, LOWER_INR_TIMES, WHOLE_BLOOD_FILTER)
        
        self.complete_to_end()

        assert verdict, 'INR failed to generate result'     

        self.sleep(5)
        
        result = self.verify_calculations()
        
        assert result, 'Failed to calculate Clot Time/INR value'
        
        self.logging.info(
            '*** Test Complete: Downloading .MES file, parsing it after INR test and verify clot time and INR calculations')
