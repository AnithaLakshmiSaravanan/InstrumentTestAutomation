'''
Created on 29th April 2020

Test for COVID Serology assay - Using Capillary sample type.

This test verifies that the software uses optical calibration values
to adjust the optical signal for each channel after FMIX command is called.

Ref: S-RD-DOUT-00230 SARS-CoV-2 Ab Assay Proc Spec

@author: TP
'''

from __future__ import absolute_import
from framework.assay_general.constants import WHOLE_BLOOD_FILTER
from framework.immuno.base_test_covid_sero import BaseTestCovidSero


class TestCovidSeroAdjustSignalsAfterFMIX(BaseTestCovidSero):


    def test_Covid_Sero_adjust_signals(self):
        '''Covid serology simulated system test.

        This test steps through the serology process to the point of
        getting a result on screen.

        The Test requires an instrumented device and strip.

        The strip detect sample detect and fluid detect points are controlled
        via the Pi breakout, the Strip used has a scanned image of the strip
        for edge detect and a barcode for the read.

        The UI is driven via the console touch command.
        
        This test could be read as::
        
            Given the UUT is ready to measure serology
            When a sample is applied
            When the door is closed 
            When the fluid detects are triggered 
            When a suitable illumination profile is given
            and the sample fluid has been mixed
            When the optical signal has been measured
            Then the signal is adjusted using optical correction factors
            for the relevant waveband, stored in instrument memory.
            
        .. note:: This test does not validate the actual result it merely
                  registers that a result was returned.
                  
        '''

        self.logging.info(
            '*** Test Start: Covid serology simulated system test - Verifying adjust signals after FMIX.')

        self.covid_sero_setup_no_patient_details(sample='Capillary', ohct_filter=WHOLE_BLOOD_FILTER)

        verdict, optical_signal_list, _ = self.run_covid_sequence_and_get_optical_values()

        assert verdict, 'COVID failed to generate result - Check if QOS is negative.'

        self.complete_to_end()

        correction_factor = self.get_spectro_corr_fluoro_corr(idx=3)

        assert self.verify_adjusted_signal(optical_signal_list, correction_factor), 'ERROR: Optical signal not corrected.'

        self.logging.info(
            '*** Test Complete: Covid serology simulated system test - Verifying adjust signals after FMIX.')

