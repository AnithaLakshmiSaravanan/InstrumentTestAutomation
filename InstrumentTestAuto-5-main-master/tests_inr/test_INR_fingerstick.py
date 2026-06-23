'''
Created on 25 Sep 2017

@author: jgf

'''

from __future__ import absolute_import
from framework.assay_general.constants import WHOLE_BLOOD_FILTER, NO_ERROR_CODE, FINGER_STICK_BLOOD
from framework.inr.base_test_inr import BaseTestInr
from framework.inr.inr_constants import (DIGIPOT_VALUES, LOWER_INR_TIMES)

class TestInr(BaseTestInr):


    def test_INR_low_smoke(self):
        '''INR Simulated Smoke Test, Low INR Range

        This test steps through the INR process to the point of
        getting a result on screen.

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
            Then an appropriate INR result is displayed

        .. note:: This test does not validate the actual result it merely
                  registers that a result was returned.


        '''
        self.logging.info(
            '*** Test Start: INR Simulated Smoke Test, Low INR Range')

        self.inr_setup_no_patient()
        
        self.spike_found = False
        verdict = self.run_inr_sequence_with_ohct( DIGIPOT_VALUES,
                                                   LOWER_INR_TIMES,
                                                   WHOLE_BLOOD_FILTER)
        
        self.complete_to_end()

        assert verdict, 'INR failed to generate result'

        result = self._verify_sample_type_and_error_code(error_code_expected=NO_ERROR_CODE,
                                                         sample_type_expected=FINGER_STICK_BLOOD)

        assert result, 'ERROR: Failed to verify Sample type and Error Code.'

        self.logging.info(
            '*** Test Complete: INR Simulated Smoke Test, Low INR Range')
