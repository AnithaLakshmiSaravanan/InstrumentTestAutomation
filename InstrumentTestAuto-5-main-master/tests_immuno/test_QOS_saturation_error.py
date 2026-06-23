'''
Testing multiple calls of QOS command to verify that the software
correctly handlest the situation where the spectro buffer is saturated.

The software should throw an error if the integration times set by
SSCPARAM before using QOS are in decreasing order.

Created on 23rd of October 2019

Ref: 8256 0596 Embedded Application APIs
Ref: S-RD-DOUT-00141 D-dimer Assay Proc Spec.

@author: TP
'''

from __future__ import absolute_import
from framework.application import application
from framework.immuno.base_test_ddimer import BaseTestImmuno
from framework.immuno.immuno_calculations import TestQOSCalculations

from framework.immuno.immuno_constants import CHANNEL_1, OPERATION_AVG_WITH_PEAK, SATURATION_VALUE

SPSC_DELAY_TIME = 500 # In milliseconds
    

class TestQOSCmdSaturationError(BaseTestImmuno):
    
    TQOSC = TestQOSCalculations()

        
    def test_qos_command_for_three_channels_saturation_error(self):
        ''' 
            This test is testing that the software correctly handles the situation where the spectro buffer is
            saturated. Then the software should switch to the second integration time and if that saturates,
            switch to the lowest integration time. If the integration times are not set in order, using the
            SSCPARAM command, from highest to lowest, then the instrument should display an error.
            
            OPTICAL_SIGNAL_ANALYSIS_AVG_WITH_PEAK = 0
            
            The QOS command is intended to quantify the optical signal of a spectrum, it produces a value
            for the waveband of interest. 
            
            The command uses the background and fluorescent spectrometer data of the specified channel.
            
                - Shall permit up to three integration times to be contained within the data buffer.
                - Shall use the data from a shorter integration time if the signal at a higher integration time is saturated.
                - Shall verify that the data within the spectrum buffers provided used the same spectrometer config.
                - Shall verify that the same number of spectra is available in both the background and fluorescent buffers.
                - Shall output the signal of one wavelength band.
                - Shall provide narrower spatial limits.

            The QOS command is highly dependent on other commands that need to run before it, so in order to test it
            the following API commands are sent to the instrument in this order:
            
            OCCONFIG 1 1750 2600
            SSCPARAM 0 50 2000 52000 2 500 550
            SSCPARAM 1 25 2000 27000 2 500 550
            SSCPARAM 2 30 2000 7000 2 500 550
            SPSC 1 0 15 3
            DELAY 2000
            SPSC 1 1 15 3
            QOS 1 0 520 540 0
            
        '''
        
        LEFT_EDGE_1 = 1750
        RIGHT_EDGE_1 = 2600
        
        INDEX_0 = 0
        INDEX_1 = 1
        INDEX_2 = 2
        
        INT_TIME_0 = 50
        INT_TIME_1 = 25
        INT_TIME_2 = 30
        
        DELAY_TIME = 2000
        EXCITATION_MODE = 2
        
        EX_TIME_0 = 52000
        EX_TIME_1 = 27000
        EX_TIME_2 = 7000
        
        WAVELENGTH_MIN = 500
        WAVELENGTH_MAX = 550
        
        WET_SCAN = 1
        DRY_SCAN = 0
        
        STEP_SIZE = 15
        NUM_OF_SPECTRA_PER_POS = 3
        
        WAVEBAND_INDEX = 1
        
        START_OF_BAND = 520
        END_OF_BAND = 540
        
        self.disable_led_check()
        
        self.logging.info(
            '*** Test Start: Testing QOS command - Invalid integration time Error.')
        
        # Setting the positions of the optical channels - channels 1, 2 and 3
        self.optical_channel_define(CHANNEL_1, LEFT_EDGE_1, RIGHT_EDGE_1)
        
        # Define the spectrometer parameters used for each measurement at a given scanning position
        # During the spatial spectrometer scan.
        self.spectrometer_scan_measurement_parameters(
            INDEX_0, INT_TIME_0, DELAY_TIME, EX_TIME_0, EXCITATION_MODE, WAVELENGTH_MIN, WAVELENGTH_MAX)
        
        self.spectrometer_scan_measurement_parameters(
            INDEX_1, INT_TIME_1, DELAY_TIME, EX_TIME_1, EXCITATION_MODE, WAVELENGTH_MIN, WAVELENGTH_MAX)

        self.spectrometer_scan_measurement_parameters(
            INDEX_2, INT_TIME_2, DELAY_TIME, EX_TIME_2, EXCITATION_MODE, WAVELENGTH_MIN, WAVELENGTH_MAX)
        
        # Performs a spatial spectrometer scan within a pre-defined channel region.
        self.scan_spectrometer_channel(CHANNEL_1, DRY_SCAN, STEP_SIZE, NUM_OF_SPECTRA_PER_POS)
        
        # Turn on the LEDs on the strip to simulate fluoroscence in sample.
        self._turn_on_leds(value=SATURATION_VALUE)
        
        self.delay()
        
        # Performs a spatial spectrometer scan within a pre-defined channel region.
        self.scan_spectrometer_channel(CHANNEL_1, WET_SCAN, STEP_SIZE, NUM_OF_SPECTRA_PER_POS)
        
        self._turn_off_sample_leds()

        # Running QOS command and calculations for channel 1
        output = self.quantify_optical_signal(CHANNEL_1, WAVEBAND_INDEX, START_OF_BAND, END_OF_BAND, OPERATION_AVG_WITH_PEAK)
        
        assert not output, 'ERROR: No invalid integration time error found.'
        
        self.logging.info(
            '*** Test Complete: Testing QOS command - Invalid integration time Error.')
