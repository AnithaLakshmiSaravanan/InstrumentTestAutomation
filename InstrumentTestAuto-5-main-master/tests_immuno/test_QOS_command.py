'''
Testing QOS command - TC-444, TC-445 and TC-446

Created on 28th May 2019

@author: TP

Check API implementation

Ref: 8256 0596 Embedded Application APIs

'''

from __future__ import absolute_import
import re

from framework.application import application
from framework.GPIO.gpio_constants import LED_LOOKUP
from framework.immuno.base_test_immuno import BaseTestImmuno
from framework.immuno.immuno_constants import (OPERATION_AVG_WITH_PEAK, OPERATION_AVG_WITH_SUBTRACTION,
                                               OPERATION_AVG_WITH_DIVISION, CHANNEL_0, QOS_TOLERANCE)


INDEX_NR_0 = 0
INDEX_NR_1 = 1
INDEX_NR_2 = 2
        
INT_TIME_0 = 50
INT_TIME_1 = 25
INT_TIME_2 = 5

DELAY_TIME = 2
EXCITATION_MODE = 2

DRY_SCAN = 0
WET_SCAN = 1

WAVELENGTH_BAND_INDEX = 0


class TestQOSCmd(BaseTestImmuno):

    @classmethod
    def setup_class(cls):
        pass  # The normal setup procedure will be performed for every test

    @classmethod
    def teardown_class(cls):
        pass  # the normal teardown procedure will be performed for every test
        
    
    def setup(self):
        """ Power cycle the instrument between tests
        """
        super(TestQOSCmd, self).setup_class()
        super(TestQOSCmd, self).setup()
        

    def teardown(self):
        """ Power cycle the instrument between tests
        """
        super(TestQOSCmd, self).teardown_class()
        
        
    def verify_qos_calculations(self, output, operation):
        output_lines = output.replace("\r", "").split("\n")
        
        wet_and_dry_measurements = r"wet: (-?\d+.\d*) dry: (-?\d+.\d*)"
        
        for line in output_lines:
            if "method" in line:
                m = re.search(wet_and_dry_measurements, line)
                if m:
                    wet = float(m.group(1))
                    dry = float(m.group(2))
                    
                    if ((operation == 0) or (operation == 1)):
                        optical_signal_calc = wet - dry
                    elif operation == 2:
                        optical_signal_calc = wet/dry
                else:
                    return False      
            elif "Optical Signal" in line:
                optical_signal_uut = line.split(":")[2].strip()
                optical_signal_uut = float(optical_signal_uut)
        
        optical_signal_diff = abs(optical_signal_calc - optical_signal_uut)
        
        self.logging.info('QOS optical signal difference: {}'.format(optical_signal_diff))
        
        return (optical_signal_diff < QOS_TOLERANCE)
    
    
    def test_qos_command_operation_1(self):
        ''' 
            This test verifies TC-444.
            
            OPTICAL_SIGNAL_ANALYSIS_AVG_WITH_SUBTRACTION = 1
            
            The QOS command is intended to quantify the optical signal of a spectrum, it produces a value
            for the waveband of interest. 
            The command uses the background and fluorescent spectrometer data
            of the specified channel.
            
                - Shall permit up to three integration times to be contained within the data buffer.
                - Shall use the data from a shorter integration time if the signal at a higher integration time is saturated.
                - Shall verify that the data within the spectrum buffers provided used the same spectrometer config.
                - Shall verify that the same number of spectra is available in both the background and fluorescent buffers.
                - Shall output the signal of one wavelength band.
                - Shall provide narrower spatial limits.
            
            This test is testing the QOS command, operation 1 = SUBTRACTION.
            
            The QOS command is highly dependent on other commands that need to run before it, so in order to test it
            the following API commands are sent to the instrument in this order:
            
            OCCONFIG 0 3800 3950
            SSCPARAM 0 50 2 52 2 520 540
            SSCPARAM 1 20 2 12 2 520 540
            SSCPARAM 2 10 2 4 2 520 540
            SPSC 0 0 10 3
            DELAY 2000
            SPSC 0 1 10 3
            QOS 0 0 540 560 1 3800 3950

            QOS Start/Stop positions are now relative instead of absolute. Above command becomes:
            QOS 0 0 540 560 1 0 0

        '''
        
        LEFT_EDGE = 3800
        RIGHT_EDGE = 3950
        
        EXCITATION_TIME_0 = 52
        EXCITATION_TIME_1 = 12
        EXCITATION_TIME_2 = 4
        
        WAVELENGTH_MIN = 520
        WAVELENGTH_MAX = 540
        
        STEP_SIZE = 10
        NUM_OF_SPECTRA_PER_POS = 3
        
        START_POSITION = 3800
        STOP_POSITION = 3950
        
        self.disable_led_check()
        
        self.logging.info(
            '*** Test Start: Testing quantify optical signal command (QOS) - operation SUBTRACTION.')
        
        self.optical_channel_define(CHANNEL_0, LEFT_EDGE, RIGHT_EDGE)
        
        self.spectrometer_scan_measurement_parameters(
            INDEX_NR_0, INT_TIME_0, DELAY_TIME, EXCITATION_TIME_0, EXCITATION_MODE, WAVELENGTH_MIN, WAVELENGTH_MAX)
        
        
        self.spectrometer_scan_measurement_parameters(
            INDEX_NR_1, INT_TIME_1, DELAY_TIME, EXCITATION_TIME_1, EXCITATION_MODE, WAVELENGTH_MIN, WAVELENGTH_MAX)


        self.spectrometer_scan_measurement_parameters(
            INDEX_NR_2, INT_TIME_2, DELAY_TIME, EXCITATION_TIME_2,EXCITATION_MODE, WAVELENGTH_MIN, WAVELENGTH_MAX)
        
        self.scan_spectrometer_channel(CHANNEL_0, DRY_SCAN, STEP_SIZE, NUM_OF_SPECTRA_PER_POS)
        
        self.turn_on_led(LED_LOOKUP["LED_0"])
        
        self.delay()
        
        self.scan_spectrometer_channel(CHANNEL_0, WET_SCAN, STEP_SIZE, NUM_OF_SPECTRA_PER_POS)
        
        output = self.quantify_optical_signal(
            CHANNEL_0, WAVELENGTH_BAND_INDEX, WAVELENGTH_MIN, WAVELENGTH_MAX, OPERATION_AVG_WITH_SUBTRACTION,
            self.qos_start_pos_correction(START_POSITION, LEFT_EDGE), self.qos_stop_pos_correction(STOP_POSITION, RIGHT_EDGE))
                                             
        assert output, 'ERROR: QOS command failed.'
        
        assert self.verify_qos_calculations(output, OPERATION_AVG_WITH_SUBTRACTION), 'ERROR: QOS calculations failed.'
        
        self.logging.info(
            '*** Test Complete: Testing quantify optical signal command (QOS) - operation SUBTRACTION.')
        
    
    def test_qos_command_operation_2(self):
        ''' 
            This test verifies TC-445.
            
            OPTICAL_SIGNAL_ANALYSIS_AVG_WITH_DIVISION = 2
            
            The QOS command is intended to quantify the optical signal of a spectrum, it produces a value
            for the waveband of interest. 
            The command uses the background and fluorescent spectrometer data of the specified channel.
            
                - Shall permit up to three integration times to be contained within the data buffer.
                - Shall use the data from a shorter integration time if the signal at a higher integration time is saturated.
                - Shall verify that the data within the spectrum buffers provided used the same spectrometer config.
                - Shall verify that the same number of spectra is available in both the background and fluorescent buffers.
                - Shall output the signal of one wavelength band.
                - Shall provide narrower spatial limits.
            
            This test is testing the QOS command, operation 2 = DIVISION.
            
            The QOS command is highly dependent on other commands that need to run before it, so in order to test it
            the following API commands are sent to the instrument in this order:
            
            OCCONFIG 0 3600 3750
            SSCPARAM 0 50 2 52 2 520 535
            SSCPARAM 1 20 2 12 2 520 535
            SSCPARAM 2 10 2 4 2 520 535
            SPSC 0 0 10 3
            DELAY 2000
            SPSC 01 10 3
            QOS 0 0 520 535 2 3650 3700

            QOS Start/Stop positions are now relative instead of absolute. Above command becomes:
            QOS 0 0 520 535 2 50 50

        '''
        
        LEFT_EDGE = 3600
        RIGHT_EDGE = 3750
        
        EXCITATION_TIME_0 = 52
        EXCITATION_TIME_1 = 12
        EXCITATION_TIME_2 = 4
        
        WAVELENGTH_MIN = 520
        WAVELENGTH_MAX = 535
        
        STEP_SIZE = 10
        NUM_OF_SPECTRA_PER_POS = 3
        
        START_POSITION = 3650
        STOP_POSITION = 3700
        
        self.disable_led_check()
                
        self.logging.info(
            '*** Test Start: Testing quantify optical signal command (QOS) - operation DIVISION.')
        
        self.optical_channel_define(CHANNEL_0, LEFT_EDGE, RIGHT_EDGE)
        
        self.spectrometer_scan_measurement_parameters(
            INDEX_NR_0, INT_TIME_0, DELAY_TIME, EXCITATION_TIME_0, EXCITATION_MODE, WAVELENGTH_MIN, WAVELENGTH_MAX)
        
        
        self.spectrometer_scan_measurement_parameters(
            INDEX_NR_1, INT_TIME_1, DELAY_TIME, EXCITATION_TIME_1, EXCITATION_MODE, WAVELENGTH_MIN, WAVELENGTH_MAX)


        self.spectrometer_scan_measurement_parameters(
            INDEX_NR_2, INT_TIME_2, DELAY_TIME, EXCITATION_TIME_2, EXCITATION_MODE, WAVELENGTH_MIN, WAVELENGTH_MAX)
        
        self.scan_spectrometer_channel(CHANNEL_0, DRY_SCAN, STEP_SIZE, NUM_OF_SPECTRA_PER_POS)
        
        self.turn_on_led(LED_LOOKUP["LED_0"])
        
        self.delay()
        
        self.scan_spectrometer_channel(CHANNEL_0, WET_SCAN, STEP_SIZE, NUM_OF_SPECTRA_PER_POS)
        
        output = self.quantify_optical_signal(
            CHANNEL_0, WAVELENGTH_BAND_INDEX, WAVELENGTH_MIN, WAVELENGTH_MAX, OPERATION_AVG_WITH_DIVISION,
            self.qos_start_pos_correction(START_POSITION, LEFT_EDGE), self.qos_stop_pos_correction(STOP_POSITION, RIGHT_EDGE))
                   
        assert output, 'ERROR: QOS command failed.'
        
        assert self.verify_qos_calculations(output, OPERATION_AVG_WITH_DIVISION), 'ERROR: QOS calculations failed.'
        
        self.logging.info(
            '*** Test Complete: Testing quantify optical signal command (QOS) - operation DIVISION.')
        
        
    def test_qos_command_operation_0(self):
        ''' 
            This test verifies TC-446.
            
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
            
            OCCONFIG 0 3600 3750
            SSCPARAM 0 50 2 52 2 520 535
            SSCPARAM 1 20 2 12 2 520 535
            SSCPARAM 2 10 2 4 2 520 535
            SPSC 0 0 10 3
            DELAY 2000
            SPSC 0 1 10 3
            QOS 0 0 520 535 2 3650 3700

            QOS Start/Stop positions are now relative instead of absolute. Above command becomes:
            QOS 0 0 520 535 2 50 50

        '''
        
        LEFT_EDGE = 3600
        RIGHT_EDGE = 3750
        
        EXCITATION_TIME_0 = 52
        EXCITATION_TIME_1 = 12
        EXCITATION_TIME_2 = 4
        
        WAVELENGTH_MIN = 520
        WAVELENGTH_MAX = 535
        
        STEP_SIZE = 10
        NUM_OF_SPECTRA_PER_POS = 3
        
        START_POSITION = 3650
        STOP_POSITION = 3700
        
        self.disable_led_check()
                
        self.logging.info(
            '*** Test Start: Testing quantify optical signal command (QOS) - operation PEAK.')
        
        self.optical_channel_define(CHANNEL_0, LEFT_EDGE, RIGHT_EDGE)
        
        self.spectrometer_scan_measurement_parameters(
            INDEX_NR_0, INT_TIME_0, DELAY_TIME, EXCITATION_TIME_0, EXCITATION_MODE, WAVELENGTH_MIN, WAVELENGTH_MAX)
        
        
        self.spectrometer_scan_measurement_parameters(
            INDEX_NR_1, INT_TIME_1, DELAY_TIME, EXCITATION_TIME_1, EXCITATION_MODE, WAVELENGTH_MIN, WAVELENGTH_MAX)


        self.spectrometer_scan_measurement_parameters(
            INDEX_NR_2, INT_TIME_2, DELAY_TIME, EXCITATION_TIME_2, EXCITATION_MODE, WAVELENGTH_MIN, WAVELENGTH_MAX)
        
        self.scan_spectrometer_channel(CHANNEL_0, DRY_SCAN, STEP_SIZE, NUM_OF_SPECTRA_PER_POS)
        
        self.turn_on_led(LED_LOOKUP["LED_0"])
        
        self.delay()
        
        self.scan_spectrometer_channel(CHANNEL_0, WET_SCAN, STEP_SIZE, NUM_OF_SPECTRA_PER_POS)
        
        output = self.quantify_optical_signal(
            CHANNEL_0, WAVELENGTH_BAND_INDEX, WAVELENGTH_MIN, WAVELENGTH_MAX, OPERATION_AVG_WITH_PEAK,
            self.qos_start_pos_correction(START_POSITION, LEFT_EDGE), self.qos_stop_pos_correction(STOP_POSITION, RIGHT_EDGE))

        assert output, 'ERROR: QOS command failed.'
        
        assert self.verify_qos_calculations(output, OPERATION_AVG_WITH_PEAK), 'ERROR: QOS calculations failed.'
        
        self.logging.info(
            '*** Test Complete: Testing quantify optical signal command (QOS) - operation PEAK.')
