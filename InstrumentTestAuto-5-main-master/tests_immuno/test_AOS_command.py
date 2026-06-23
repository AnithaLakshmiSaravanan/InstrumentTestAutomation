'''
Testing the AOS command - Average the optical signals from three channels and
saving the average at channel 1.

Created on 2nd of December 2019

@author: TP

Check API implementation of AOS command

Ref: 8256 0596 Embedded Application APIs
Ref: S-RD-DOUT-00141 D-dimer Assay Proc Spec

'''

from __future__ import absolute_import
import re

from framework.application import application
from framework.immuno.base_test_immuno import BaseTestImmuno
from framework.immuno.immuno_calculations import TestQOSCalculations

from framework.immuno.immuno_constants import (CHANNEL_0, CHANNEL_1, CHANNEL_2, CHANNEL_3,
                                               CHANNEL_4, OPERATION_AVG_WITH_PEAK)


SPSC_DELAY_TIME_MS = 500

FLUORO_CORR_INDEX = 1 # The correction factor to apply
MIN_VAR_LIMIT = 0.5 # Minimum variation limit - fail condition
MAX_VAR_LIMIT = 20.0 # Minimum variation limit - pass condition
CHANNEL_BITFIELD = 14 # Channels to include in averaging

WAVEBAND_INDEX = 0

START_OF_BAND = 525
END_OF_BAND = 540

TOLERANCE = 0.001
    

class TestAOSCmd(BaseTestImmuno):
    
    TQOSC = TestQOSCalculations()

    @classmethod
    def setup_class(cls):
        pass # Performed as part of "test setup"
    
    
    @classmethod
    def teardown_class(cls, format_sd=False):
        pass # Performed as part of "test teardown"
    
    
    def setup(self):
        """ Power cycle the instrument between tests to clear out the buffer.
        """
        super(TestAOSCmd, self).setup_class(nfc_tag='', nfc_fail_hard=False)
        super(TestAOSCmd, self).setup()
        

    def teardown(self):
        """ Power cycle the instrument between tests to clear out the buffer.
        """
        super(TestAOSCmd, self).teardown_class()

        
    def _get_average_optical_signal_params(self, output):
        ''' Method to get the average of the three channels, maximum optcial signal,
            minimum optical signal and the max to mean and min to mean variation.
        '''
        
        AOS_average = r"AOS average:(-?\d+.\d*)"
        AOS_max_optical_signal = r"AOS MaxOpticalSigValue:(-?\d+.\d*)"
        AOS_min_optical_signal = r"AOS MinOpticalSigValue:(-?\d+.\d*)"
        mean_to_max_min_variation = r"AOS meanToMaxOptSignalVariation:(-?\d+.\d*), meanToMinOptSignalVariation:(-?\d+.\d*)"
        
        aos_list = []

        output_lines = output.replace("\r", "").split("\n")

        for line in output_lines:
            if "AOS average" in line:
                m = re.search(AOS_average, line)
                if m:
                    average = float(m.group(1))
                    aos_list.append(average)
            elif "AOS Max" in line:
                m = re.search(AOS_max_optical_signal, line)
                if m:
                    max_optical_signal = float(m.group(1))
                    aos_list.append(max_optical_signal)
            elif "AOS Min" in line:
                m = re.search(AOS_min_optical_signal, line)
                if m:
                    min_optical_signal = float(m.group(1))
                    aos_list.append(min_optical_signal)
            elif "AOS mean" in line:
                m = re.search(mean_to_max_min_variation, line)
                if m:
                    mean_to_max = float(m.group(1))
                    mean_to_min = float(m.group(2))
                    aos_list.append(mean_to_max)
                    aos_list.append(mean_to_min)

        return aos_list
        
    
    def _calculate_average_optical_signal(self, optical_signal_chan_1, optical_signal_chan_2,
                                           optical_signal_chan_3):
        ''' Method to calculate the average of the three channels using the optical signal
            from channels 1, 2 and 3 and to calculate the max to mean and min to mean variance.
        '''
        
        optical_signals = []
        
        optical_signals.append(optical_signal_chan_1)
        optical_signals.append(optical_signal_chan_2)
        optical_signals.append(optical_signal_chan_3)
        
        average = sum(optical_signals)/len(optical_signals)
        min_optical_signal = min(optical_signals)
        max_optical_signal = max(optical_signals)
        
        mean_to_max_opt_signal_var = ((100.0 * (max_optical_signal - average))/average)
        mean_to_min_opt_signal_var = ((100.0 * (average - min_optical_signal))/average)
        
        self.logging.info('AOS average: {}'.format(average))
        self.logging.info('AOS MaxOpticalSigValue: {}'.format(max_optical_signal))
        self.logging.info('AOS MinOpticalSigValue: {}'.format(min_optical_signal))
        self.logging.info('AOS meanToMaxOptSignalVariatio: {}'.format(mean_to_max_opt_signal_var))
        self.logging.info('AOS meanToMinOptSignalVariatio: {}'.format(mean_to_min_opt_signal_var))
        
        return [average, max_optical_signal, min_optical_signal, mean_to_max_opt_signal_var, mean_to_min_opt_signal_var]
    
    
    def verify_aos_variation_calculation(self, aos_list_uut, aos_list_test):
        ''' Method to check if the results from averaging the optical signals and 
            calculating the percentage difference between mean and maximum and minimum
            optical signal from the test and from unit under test are the same.
        '''
        
        assert len(aos_list_uut) == len(aos_list_test)
        assert len(aos_list_uut) != 0
        
        return sum([abs(u - t) <= TOLERANCE for u, t in zip(aos_list_uut, aos_list_test)]) == len(aos_list_uut)
    
    
    def run_command_sequence_for_aos(self):
        ''' 
            The QOS command is highly dependent on other commands that need to run before it, so in order to test it
            the following API commands are sent to the instrument in this order:
            
            OCCONFIG 1 1700 2700;
            OCCONFIG 2 2500 3500;
            OCCONFIG 3 3400 4100;
            
            SSCPARAM 0 50 2000 52000 2 500 550;
            SSCPARAM 1 25 2000 27000 2 500 550;
            SSCPARAM 2 5 2000 7000 2 500 550;
            
            SPSC 1 0 15 3;
            DELAY 500;
            SPSC 2 0 15 3;
            DELAY 500;
            SPSC 3 0 15 3;
            
            Turn LEDs ON.
            DELAY 2000;
            
            SPSC 1 1 15 3;
            DELAY 500;
            SPSC 2 1 15 3;
            DELAY 500;
            SPSC 3 1 15 3;
            DELAY 500;

        '''
        
        LEFT_EDGE_1 = 1700
        RIGHT_EDGE_1 = 2700
        LEFT_EDGE_2 = 2500
        RIGHT_EDGE_2 = 3500
        LEFT_EDGE_3 = 3400
        RIGHT_EDGE_3 = 4100
        
        INDEX_0 = 0
        INDEX_1 = 1
        INDEX_2 = 2
        
        INT_TIME_0_MS = 50
        INT_TIME_1_MS = 25
        INT_TIME_2_MS = 5
        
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
        
        # Setting the positions of the optical channels - channels 1, 2 and 3
        self.optical_channel_define(CHANNEL_1, LEFT_EDGE_1, RIGHT_EDGE_1)
        
        self.optical_channel_define(CHANNEL_2, LEFT_EDGE_2, RIGHT_EDGE_2)
        
        self.optical_channel_define(CHANNEL_3, LEFT_EDGE_3, RIGHT_EDGE_3)
        
        # Define the spectrometer parameters used for each measurement at a given scanning position
        # During the spatial spectrometer scan.
        self.spectrometer_scan_measurement_parameters(
            INDEX_0, INT_TIME_0_MS, DELAY_TIME, EX_TIME_0, EXCITATION_MODE, WAVELENGTH_MIN, WAVELENGTH_MAX)
        
        self.spectrometer_scan_measurement_parameters(
            INDEX_1, INT_TIME_1_MS, DELAY_TIME, EX_TIME_1, EXCITATION_MODE, WAVELENGTH_MIN, WAVELENGTH_MAX)

        self.spectrometer_scan_measurement_parameters(
            INDEX_2, INT_TIME_2_MS, DELAY_TIME, EX_TIME_2, EXCITATION_MODE, WAVELENGTH_MIN, WAVELENGTH_MAX)
        
        # Performs a spatial spectrometer scan within a pre-defined channel region.
        self.scan_spectrometer_channel(CHANNEL_1, DRY_SCAN, STEP_SIZE, NUM_OF_SPECTRA_PER_POS)
        
        self.delay(SPSC_DELAY_TIME_MS)
        
        # Performs a spatial spectrometer scan within a pre-defined channel region.
        self.scan_spectrometer_channel(CHANNEL_2, DRY_SCAN, STEP_SIZE, NUM_OF_SPECTRA_PER_POS)
        
        self.delay(SPSC_DELAY_TIME_MS)
        
        # Performs a spatial spectrometer scan within a pre-defined channel region.
        self.scan_spectrometer_channel(CHANNEL_3, DRY_SCAN, STEP_SIZE, NUM_OF_SPECTRA_PER_POS)
        
        # Turn on the LEDs on the strip to simulate fluoroscence in sample.
        self._turn_on_sample_leds()
        
        self.delay()
        
        # Performs a spatial spectrometer scan within a pre-defined channel region.
        self.scan_spectrometer_channel(CHANNEL_1, WET_SCAN, STEP_SIZE, NUM_OF_SPECTRA_PER_POS)
        
        self.delay(SPSC_DELAY_TIME_MS)
        
        # Performs a spatial spectrometer scan within a pre-defined channel region.
        self.scan_spectrometer_channel(CHANNEL_2, WET_SCAN, STEP_SIZE, NUM_OF_SPECTRA_PER_POS)
        
        self.delay(SPSC_DELAY_TIME_MS)
        
        # Performs a spatial spectrometer scan within a pre-defined channel region.
        self.scan_spectrometer_channel(CHANNEL_3, WET_SCAN, STEP_SIZE, NUM_OF_SPECTRA_PER_POS)
        
        self.delay(SPSC_DELAY_TIME_MS)
        
        self._turn_off_sample_leds()
        
        
    def test_aos_command_for_3_channels_pass(self):
        ''' 
            This test verifies that the instrument uses the AOS command
            to average the optical signals of three channels and checks
            that the outcome is within an allowed difference range.
            
            The test runs series of commands necessary to test the AOS command.
            In this case, the command takes optical signal from channels
            1, 2 and 3 and corrects them using optical signal correct command
            before averaging the three channels and placing the result in channel 0.
            
            The difference, in percentage, between max and mean and min and mean
            cannot exceed the variation limit in the command, 20.0% in this case.
            
            QOS 1 0 525 540 0;
            OPTICAL_SIGNAL_CORRECT 2 1 0;
            QOS 2 0 525 540 0;
            OPTICAL_SIGNAL_CORRECT 2 1 0;
            QOS 3 0 525 540 0;
            OPTICAL_SIGNAL_CORRECT 2 1 0;
            AOS 14 0 0 20.0;

        '''
        self.disable_led_check()
        
        self.logging.info(
            '*** Test Start: Testing averaging optical signals in channels 1, 2 and 3 - PASS.')
        
        self.run_command_sequence_for_aos()
        
        # Running QOS command and calculations for channel 1
        output = self.quantify_optical_signal(CHANNEL_1, WAVEBAND_INDEX, START_OF_BAND, END_OF_BAND, OPERATION_AVG_WITH_PEAK)
        
        assert output, 'ERROR: QOS command failed.'
        
        output = self.optical_signal_correct(CHANNEL_2, FLUORO_CORR_INDEX, WAVEBAND_INDEX)
        
        optical_signal_list_chan_1 = self._get_optical_signal_params(output)
        
        # Running QOS command and calculations for channel 2
        output = self.quantify_optical_signal(CHANNEL_2, WAVEBAND_INDEX, START_OF_BAND, END_OF_BAND, OPERATION_AVG_WITH_PEAK)
        
        assert output, 'ERROR: QOS command failed.'
        
        output = self.optical_signal_correct(CHANNEL_3, FLUORO_CORR_INDEX, WAVEBAND_INDEX)
        
        optical_signal_list_chan_2 = self._get_optical_signal_params(output)
        
        # Running QOS command and calculations for channel 3
        output = self.quantify_optical_signal(CHANNEL_3, WAVEBAND_INDEX, START_OF_BAND, END_OF_BAND, OPERATION_AVG_WITH_PEAK)
        
        assert output, 'ERROR: QOS command failed.'
        
        output = self.optical_signal_correct(CHANNEL_4, FLUORO_CORR_INDEX, WAVEBAND_INDEX)
        
        optical_signal_list_chan_3 = self._get_optical_signal_params(output)
        
        output = self.calculate_average_of_signal(CHANNEL_BITFIELD, CHANNEL_0, WAVEBAND_INDEX, MAX_VAR_LIMIT)
        
        assert output, 'ERROR: AOS beyond allowed variation limit.'
        
        aos_list_uut = self._get_average_optical_signal_params(output)
        
        aos_list_test = self._calculate_average_optical_signal(optical_signal_list_chan_1[0]["corrected_signal"],
                                                               optical_signal_list_chan_2[0]["corrected_signal"],
                                                               optical_signal_list_chan_3[0]["corrected_signal"])
        
        assert self.verify_aos_variation_calculation(aos_list_uut, aos_list_test), 'ERROR - Failed to verify AOS command.' 
        
        self.logging.info(
            '*** Test Complete: Testing averaging optical signals in channels 1, 2 and 3 - PASS.')
        
        
    def test_aos_command_for_3_channels_fail(self):
        ''' 
            This test verifies that the instrument uses the AOS command
            to average the optical signals of three channels and checks
            that the outcome is within an allowed difference range.
            
            The test runs series of commands necessary to test the AOS command.
            In this case, the command takes optical signal from channels
            1, 2 and 3 and corrects them using optical signal correct command
            before averaging the three channels and placing the result in channel 0.
            
            The difference, in percentage, between max and mean and min and mean
            cannot exceed the variation limit in the command, 2.0% in this case.
            If the difference is more than 2.0%, the command should report an error.
            
            QOS 1 0 525 540 0;
            OPTICAL_SIGNAL_CORRECT 2 1 0;
            QOS 2 0 525 540 0;
            OPTICAL_SIGNAL_CORRECT 2 1 0;
            QOS 3 0 525 540 0;
            OPTICAL_SIGNAL_CORRECT 2 1 0;
            AOS 14 0 0 0.5;

        '''
        self.disable_led_check()
        
        self.logging.info(
            '*** Test Start: Testing averaging optical signals in channels 1, 2 and 3 - FAIL.')
        
        self.run_command_sequence_for_aos()
        
        # Running QOS command and calculations for channel 1
        output = self.quantify_optical_signal(CHANNEL_1, WAVEBAND_INDEX, START_OF_BAND, END_OF_BAND, OPERATION_AVG_WITH_PEAK)
        
        assert output, 'ERROR: QOS command failed.'
        
        self.optical_signal_correct(CHANNEL_2, FLUORO_CORR_INDEX, WAVEBAND_INDEX)
        
        self._get_optical_signal_params(output)
        
        # Running QOS command and calculations for channel 2
        output = self.quantify_optical_signal(CHANNEL_2, WAVEBAND_INDEX, START_OF_BAND, END_OF_BAND, OPERATION_AVG_WITH_PEAK)
        
        assert output, 'ERROR: QOS command failed.'
        
        self.optical_signal_correct(CHANNEL_3, FLUORO_CORR_INDEX, WAVEBAND_INDEX)
        
        # Running QOS command and calculations for channel 3
        output = self.quantify_optical_signal(CHANNEL_3, WAVEBAND_INDEX, START_OF_BAND, END_OF_BAND, OPERATION_AVG_WITH_PEAK)
        
        assert output, 'ERROR: QOS command failed.'
        
        self.optical_signal_correct(CHANNEL_4, FLUORO_CORR_INDEX, WAVEBAND_INDEX)
        
        output = self.calculate_average_of_signal(CHANNEL_BITFIELD, CHANNEL_0, WAVEBAND_INDEX, MIN_VAR_LIMIT)
        
        assert not output, 'ERROR: AOS not beyond allowed variation limit.'
        
        self.logging.info(
            '*** Test Complete: Testing averaging optical signals in channels 1, 2 and 3 - FAIL.')
