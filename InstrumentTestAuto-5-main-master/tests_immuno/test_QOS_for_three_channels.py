'''
Testing multiple calls of QOS command to verify DDIMER Script.

Created on 12th of September 2019

@author: TP

Check API implementation

Ref: 8256 0596 Embedded Application APIs
Ref: S-RD-DOUT-00141 D-dimer Assay Proc Spec R1d5

'''

from __future__ import absolute_import
from framework.application import application
from framework.immuno.base_test_immuno import BaseTestImmuno
from framework.immuno.immuno_calculations import TestQOSCalculations

from framework.immuno.immuno_constants import CHANNEL_1, CHANNEL_2, CHANNEL_3, OPERATION_AVG_WITH_PEAK

SPSC_DELAY_TIME = 500 # In milliseconds
    

class TestQOSCmd(BaseTestImmuno):
    
    TQOSC = TestQOSCalculations()

        
    def test_qos_command_operation_peak_for_3_channels(self):
        ''' 
            This test verifies that the instrument displays a result using three channels.
            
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
            
            This test is testing the QOS command, operation 0 = PEAK.
            
            The QOS command is highly dependent on other commands that need to run before it, so in order to test it
            the following API commands are sent to the instrument in this order:
            
            OCCONFIG 1 1700 2700;
            OCCONFIG 2 2500 3500;
            OCCONFIG 3 3400 4100;
            
            SSCPARAM 0 50 2000 52000 2 520 540;
            SSCPARAM 1 25 2000 27000 2 520 540;
            SSCPARAM 2 5 2000 7000 2 520 540;
            
            SPSC 1 0 10 3;
            DELAY 500;
            SPSC 2 0 10 3;
            DELAY 500;
            SPSC 3 0 10 3;
            
            Turn LEDs ON.
            DELAY 2000;
            
            SPSC 1 1 10 3;
            DELAY 500;
            SPSC 2 1 10 3;
            DELAY 500;
            SPSC 3 1 10 3;
            DELAY 500;
            
            QOS 1 0 520 540 0;
            QOS 2 0 520 540 0;
            QOS 3 0 520 540 0;

        '''
        
        LEFT_EDGE_1 = 1700
        RIGHT_EDGE_1 = 2700
        LEFT_EDGE_2 = 2500
        RIGHT_EDGE_2 = 3500
        LEFT_EDGE_3 = 3400
        RIGHT_EDGE_3 = 4100
        
        START_POS_1 = 1700
        STOP_POS_1 = 2700
        START_POS_2 = 2500
        STOP_POS_2 = 3500
        START_POS_3 = 3400
        STOP_POS_3 = 4100
        
        INDEX_0 = 0
        INDEX_1 = 1
        INDEX_2 = 2
        
        INT_TIME_0 = 50
        INT_TIME_1 = 25
        INT_TIME_2 = 5
        
        DELAY_TIME = 2000
        EXCITATION_MODE = 2
        
        EX_TIME_0 = 52000
        EX_TIME_1 = 27000
        EX_TIME_2 = 7000
        
        WAVELENGTH_MIN = 520
        WAVELENGTH_MAX = 540
        
        WET_SCAN = 1
        DRY_SCAN = 0
        
        STEP_SIZE = 10
        NUM_OF_SPECTRA_PER_POS = 3
        
        WAVEBAND_INDEX = 0
        
        START_OF_BAND = 520
        END_OF_BAND = 540
        
        self.disable_led_check()
                
        self.logging.info(
            '*** Test Start: Testing multiple calls of QOS command - channels 1, 2 and 3.')
        
        window_size = self.get_pixel_window_size(WAVELENGTH_MIN, WAVELENGTH_MAX)
        
        # Setting the positions of the optical channels - channels 1, 2 and 3
        self.optical_channel_define(CHANNEL_1, LEFT_EDGE_1, RIGHT_EDGE_1)
        
        self.optical_channel_define(CHANNEL_2, LEFT_EDGE_2, RIGHT_EDGE_2)
        
        self.optical_channel_define(CHANNEL_3, LEFT_EDGE_3, RIGHT_EDGE_3)
        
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
        
        self.delay(SPSC_DELAY_TIME)
        
        # Performs a spatial spectrometer scan within a pre-defined channel region.
        self.scan_spectrometer_channel(CHANNEL_2, DRY_SCAN, STEP_SIZE, NUM_OF_SPECTRA_PER_POS)
        
        self.delay(SPSC_DELAY_TIME)
        
        # Performs a spatial spectrometer scan within a pre-defined channel region.
        self.scan_spectrometer_channel(CHANNEL_3, DRY_SCAN, STEP_SIZE, NUM_OF_SPECTRA_PER_POS)
        
        # Turn on the LEDs on the strip to simulate fluoroscence in sample.
        self._turn_on_three_sample_leds()
        
        self.delay()
        
        # Performs a spatial spectrometer scan within a pre-defined channel region.
        self.scan_spectrometer_channel(CHANNEL_1, WET_SCAN, STEP_SIZE, NUM_OF_SPECTRA_PER_POS)
        
        self.delay(SPSC_DELAY_TIME)
        
        # Performs a spatial spectrometer scan within a pre-defined channel region.
        self.scan_spectrometer_channel(CHANNEL_2, WET_SCAN, STEP_SIZE, NUM_OF_SPECTRA_PER_POS)
        
        self.delay(SPSC_DELAY_TIME)
        
        # Performs a spatial spectrometer scan within a pre-defined channel region.
        self.scan_spectrometer_channel(CHANNEL_3, WET_SCAN, STEP_SIZE, NUM_OF_SPECTRA_PER_POS)
        
        self.delay(SPSC_DELAY_TIME)
        
        self._turn_off_sample_leds()
        
        # Used to quantify the optical signal of a spectrum, generated by a fluoroscence and a background
        # measurement of the same type and producing a single value for each wavelength of interest.
        # Running QOS command and calculations for channel 1
        output = self.quantify_optical_signal(CHANNEL_1, WAVEBAND_INDEX, START_OF_BAND, END_OF_BAND, OPERATION_AVG_WITH_PEAK)
        
        assert output, 'ERROR: QOS command failed.'
        
        dry_uut, wet_uut, int_time, _offset, QOS_value_uut = self.return_qos_calculations_params(output)
        
        spdg_data_dry_for_QOS, spdg_data_wet_for_QOS = self.TQOSC.get_spectro_data_for_QOS_calculations(
            START_POS_1, STOP_POS_1, LEFT_EDGE_1, RIGHT_EDGE_1, STEP_SIZE, CHANNEL_1, NUM_OF_SPECTRA_PER_POS,
            window_size, WAVELENGTH_MIN, WAVELENGTH_MAX, START_OF_BAND, END_OF_BAND)
        
        result = self.TQOSC.verify_QOS_calculations(
            spdg_data_dry_for_QOS, spdg_data_wet_for_QOS, NUM_OF_SPECTRA_PER_POS, OPERATION_AVG_WITH_PEAK,
            wet_uut, dry_uut, int_time, INT_TIME_0, INT_TIME_1, INT_TIME_2, QOS_value_uut)
        
        assert result, 'ERROR: Verifying QOS calculations failed.'
        
        # Running QOS command and calculations for channel 2
        output = self.quantify_optical_signal(CHANNEL_2, WAVEBAND_INDEX, START_OF_BAND, END_OF_BAND, OPERATION_AVG_WITH_PEAK)
        
        assert output, 'ERROR: QOS command failed.'
        
        dry_uut, wet_uut, int_time, _offset, QOS_value_uut = self.return_qos_calculations_params(output)
        
        spdg_data_dry_for_QOS, spdg_data_wet_for_QOS = self.TQOSC.get_spectro_data_for_QOS_calculations(
            START_POS_2, STOP_POS_2, LEFT_EDGE_2, RIGHT_EDGE_2, STEP_SIZE, CHANNEL_2, NUM_OF_SPECTRA_PER_POS,
            window_size, WAVELENGTH_MIN, WAVELENGTH_MAX, START_OF_BAND, END_OF_BAND)
        
        result = self.TQOSC.verify_QOS_calculations(
            spdg_data_dry_for_QOS, spdg_data_wet_for_QOS, NUM_OF_SPECTRA_PER_POS, OPERATION_AVG_WITH_PEAK,
            wet_uut, dry_uut, int_time, INT_TIME_0, INT_TIME_1, INT_TIME_2, QOS_value_uut)
        
        assert result, 'ERROR: Verifying QOS calculations failed.'
        
        # Running QOS command and calculations for channel 3
        output = self.quantify_optical_signal(CHANNEL_3, WAVEBAND_INDEX, START_OF_BAND, END_OF_BAND, OPERATION_AVG_WITH_PEAK)
        
        assert output, 'ERROR: QOS command failed.'
        
        dry_uut, wet_uut, int_time, _offset, QOS_value_uut = self.return_qos_calculations_params(output)
        
        spdg_data_dry_for_QOS, spdg_data_wet_for_QOS = self.TQOSC.get_spectro_data_for_QOS_calculations(
            START_POS_3, STOP_POS_3, LEFT_EDGE_3, RIGHT_EDGE_3, STEP_SIZE, CHANNEL_3, NUM_OF_SPECTRA_PER_POS,
            window_size, WAVELENGTH_MIN, WAVELENGTH_MAX, START_OF_BAND, END_OF_BAND)
        
        result = self.TQOSC.verify_QOS_calculations(
            spdg_data_dry_for_QOS, spdg_data_wet_for_QOS, NUM_OF_SPECTRA_PER_POS, OPERATION_AVG_WITH_PEAK,
            wet_uut, dry_uut, int_time, INT_TIME_0, INT_TIME_1, INT_TIME_2, QOS_value_uut)
        
        assert result, 'ERROR: Verifying QOS calculations failed.'
        
        self.logging.info(
            '*** Test Complete: Testing multiple calls of QOS command - channels 1, 2 and 3.')
