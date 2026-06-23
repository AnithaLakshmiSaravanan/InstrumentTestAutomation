'''
Calibrating the LEDs on the Covid-19 assay strip to get
a consistent optical signal at all channels.

Created on 19th of November 2019

@author: TP

Check API implementation

Ref: 8256 0596 Embedded Application APIs
S-RD-DOUT-00230 SARS-CoV-2 IgGIgM Assay Proc Spec

'''

from __future__ import absolute_import
import os
import shutil
import tempfile

from framework.config.config import PER_UUT_CONFIG
from framework.GPIO.gpio_constants import LED_PIN_RANGE
from framework.immuno.base_test_immuno import BaseTestImmuno
from framework.immuno.immuno_constants import CHANNEL_0, CHANNEL_1, CHANNEL_2, CHANNEL_3, OPERATION_AVG_WITH_PEAK
from six.moves import map


SPSC_DELAY_TIME = 500 # In milliseconds

# Limits for calibrating normal LED values
OPTICAL_SIGNAL_COVID_LOW = 2000
OPTICAL_SIGNAL_COVID_HIGH = 80000

# Limits for calibrating lower LED values
OPTICAL_SIGNAL_COVID_LOWER_LOW = 20
OPTICAL_SIGNAL_COVID_LOWER_HIGH = 1000

LED_START = 27
LED_END = 65
LED_STEP_SIZE = 1

FILENAME = '/tmp/QOS_and_LED_covid_cal_values.csv'

WHITE_VALUE_COVID_0_STR = 'WHITE_VALUE_COVID_0' # Corresponds to LED pin 27
WHITE_VALUE_COVID_1_STR = 'WHITE_VALUE_COVID_1' # Corresponds to LED pin 26
WHITE_VALUE_COVID_2_STR = 'WHITE_VALUE_COVID_2' # Corresponds to LED pin 25
WHITE_VALUE_COVID_3_STR = 'WHITE_VALUE_COVID_3' # Corresponds to LED pin 24

WHITE_VALUE_COVID_LOW_0_STR = 'WHITE_VALUE_COVID_LOW_0' # Corresponds to LED pin 27
WHITE_VALUE_COVID_LOW_1_STR = 'WHITE_VALUE_COVID_LOW_1' # Corresponds to LED pin 26
WHITE_VALUE_COVID_LOW_2_STR = 'WHITE_VALUE_COVID_LOW_2' # Corresponds to LED pin 25
WHITE_VALUE_COVID_LOW_3_STR = 'WHITE_VALUE_COVID_LOW_3' # Corresponds to LED pin 24
UPDATE_INI = 'UPDATE_INI'


class TestCalibrateCovidLeds(BaseTestImmuno):
    
    
    def _turn_on_varying_intensity_sample_leds(self, LED_VARYING_INTENSITY):
        # LEDs for channels 1, 2 and 3 as channel 0 is control solution.
        for idx, led in enumerate(LED_PIN_RANGE):
            self.strip.write_pot(led, LED_VARYING_INTENSITY[idx])
            
            
    def write_out_csv_file(self, led_and_qos_values, file_name):
        """ Writing LED and QOS values to a .csv file """
        
        header = ['LED 1', 'LED 2', 'LED 3', 'LED 4', 'QOS 3', 'QOS 2', 'QOS 1', 'QOS 0']
        with open(file_name, 'w+') as outfile:
            outfile.write(','.join(header))
            outfile.write('\r\n')
            for item in led_and_qos_values:
                outfile.write(','.join(map(str, item)))
                outfile.write('\r\n')
                
                
    def get_LED_intensity_values(self, qos_values, led_values):
        LED_value_1 = 0
        LED_value_2 = 0
        LED_value_3 = 0
        LED_value_4 = 0
        
        LED_calibration_lst = [LED_value_1, LED_value_2, LED_value_3, LED_value_4]
        LED_low_calibration_lst = [LED_value_1, LED_value_2, LED_value_3, LED_value_4]
        
        # Make sure it takes the highest QOS value in the list
        prev_val_high_0 = 0.0
        prev_val_high_1 = 0.0
        prev_val_high_2 = 0.0
        prev_val_high_3 = 0.0
        prev_val_low_0 = 0.0
        prev_val_low_1 = 0.0
        prev_val_low_2 = 0.0
        prev_val_low_3 = 0.0
        
        for lst_idx, lst in enumerate(qos_values):
            for idx, val in enumerate(lst):
                if (OPTICAL_SIGNAL_COVID_LOW <= val <= OPTICAL_SIGNAL_COVID_HIGH):
                    if idx == 0:
                        if val > prev_val_high_0:
                            LED_value = led_values[lst_idx][idx]
                            LED_calibration_lst[idx] = LED_value
                            prev_val_high_0 = val
                    elif idx == 1:
                        if val > prev_val_high_1:
                            LED_value = led_values[lst_idx][idx]
                            LED_calibration_lst[idx] = LED_value
                            prev_val_high_1 = val
                    elif idx == 2:
                        if val > prev_val_high_2:
                            LED_value = led_values[lst_idx][idx]
                            LED_calibration_lst[idx] = LED_value
                            prev_val_high_2 = val
                    elif idx == 3:
                        if val > prev_val_high_3:
                            LED_value = led_values[lst_idx][idx]
                            LED_calibration_lst[idx] = LED_value
                            prev_val_high_3 = val
                elif (OPTICAL_SIGNAL_COVID_LOWER_LOW <= val <= OPTICAL_SIGNAL_COVID_LOWER_HIGH):
                    if idx == 0:
                        if val > prev_val_low_0:
                            LED_value = led_values[lst_idx][idx]
                            LED_low_calibration_lst[idx] = LED_value 
                            prev_val_low_0 = val
                    elif idx == 1:
                        if val > prev_val_low_1:
                            LED_value = led_values[lst_idx][idx]
                            LED_low_calibration_lst[idx] = LED_value
                            prev_val_low_1 = val
                    elif idx == 2:
                        if val > prev_val_low_2:
                            LED_value = led_values[lst_idx][idx]
                            LED_low_calibration_lst[idx] = LED_value
                            prev_val_low_2 = val
                    elif idx == 3:
                        if val > prev_val_low_3:
                            LED_value = led_values[lst_idx][idx]
                            LED_low_calibration_lst[idx] = LED_value
                            prev_val_low_3 = val                 
                        
        return LED_calibration_lst, LED_low_calibration_lst
    
    
    def _update_ini_file(self, LED_calibration_lst, LED_low_calibration_lst):
        """
        Updates uut_config.ini file in the UUT with the appropriate white values for
        optical signals for Immuno assay testing.
        Args:
           white_value_0 (int): The appropriate white value suitable for channel 0
           white_value_1 (int): The appropriate white value suitable for channel 1
           white_value_2 (int): The appropriate white value suitable for channel 2
           white_value_3 (int): The appropriate white value suitable for channel 3
        Returns:
            None
        """
        
        white_value_0 = LED_calibration_lst[3] # White value 0 is for LED 4
        white_value_1 = LED_calibration_lst[2] # White value 1 is for LED 3
        white_value_2 = LED_calibration_lst[1] # White value 2 is for LED 2
        white_value_3 = LED_calibration_lst[0] # White value 3 is for LED 1
        
        white_value_low_0 = LED_low_calibration_lst[3] # White value 0 is for LED 4
        white_value_low_1 = LED_low_calibration_lst[2] # White value 1 is for LED 3
        white_value_low_2 = LED_low_calibration_lst[1] # White value 2 is for LED 2
        white_value_low_3 = LED_low_calibration_lst[0] # White value 3 is for LED 1
        
        try:
            with open(PER_UUT_CONFIG, 'r') as fin:
                with tempfile.NamedTemporaryFile(suffix='.ini', delete=False) as fout:
                    lines = fin.readlines()
                    for line in lines:
                        if WHITE_VALUE_COVID_0_STR in line:
                            fout.write("{} = {}\n".format(WHITE_VALUE_COVID_0_STR, white_value_0))
                            self.logging.info('The {} file has been updated with white '
                                              'value of {}'.format(PER_UUT_CONFIG, white_value_0))
                            continue
                        elif WHITE_VALUE_COVID_1_STR in line:
                            fout.write("{} = {}\n".format(WHITE_VALUE_COVID_1_STR, white_value_1))
                            self.logging.info('The {} file has been updated with white '
                                              'value of {}'.format(PER_UUT_CONFIG, white_value_1))
                            continue
                        elif WHITE_VALUE_COVID_2_STR in line:
                            fout.write("{} = {}\n".format(WHITE_VALUE_COVID_2_STR, white_value_2))
                            self.logging.info('The {} file has been updated with white '
                                              'value of {}'.format(PER_UUT_CONFIG, white_value_2))
                            continue
                        elif WHITE_VALUE_COVID_3_STR in line:
                            fout.write("{} = {}\n".format(WHITE_VALUE_COVID_3_STR, white_value_3))
                            self.logging.info('The {} file has been updated with white '
                                              'value of {}'.format(PER_UUT_CONFIG, white_value_3))
                            continue
                        elif WHITE_VALUE_COVID_LOW_0_STR in line:
                            fout.write("{} = {}\n".format(WHITE_VALUE_COVID_LOW_0_STR, white_value_low_0))
                            self.logging.info('The {} file has been updated with white '
                                              'value of {}'.format(PER_UUT_CONFIG, white_value_low_0))
                            continue
                        elif WHITE_VALUE_COVID_LOW_1_STR in line:
                            fout.write("{} = {}\n".format(WHITE_VALUE_COVID_LOW_1_STR, white_value_low_1))
                            self.logging.info('The {} file has been updated with white '
                                              'value of {}'.format(PER_UUT_CONFIG, white_value_low_1))
                            continue
                        elif WHITE_VALUE_COVID_LOW_2_STR in line:
                            fout.write("{} = {}\n".format(WHITE_VALUE_COVID_LOW_2_STR, white_value_low_2))
                            self.logging.info('The {} file has been updated with white '
                                              'value of {}'.format(PER_UUT_CONFIG, white_value_low_2))
                            continue
                        elif WHITE_VALUE_COVID_LOW_3_STR in line:
                            fout.write("{} = {}\n".format(WHITE_VALUE_COVID_LOW_3_STR, white_value_low_3))
                            self.logging.info('The {} file has been updated with white '
                                              'value of {}'.format(PER_UUT_CONFIG, white_value_low_3))
                            continue
                        fout.write(line)
            shutil.move(fout.name, PER_UUT_CONFIG)
        except:
            self.logging.warning('Could not update {} with white value'.format(PER_UUT_CONFIG))
        finally:
            if os.path.exists(fout.name):
                os.remove(fout.name)
                
                
    def running_QOS_sequence(self, led_varying_intensity):
        LEFT_EDGE_0 = 1200
        RIGHT_EDGE_0 = 1900
        LEFT_EDGE_1 = 1900
        RIGHT_EDGE_1 = 2700
        LEFT_EDGE_2 = 2700
        RIGHT_EDGE_2 = 3500
        LEFT_EDGE_3 = 3500
        RIGHT_EDGE_3 = 4100
        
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
        WAVELENGTH_MAX = 570
        
        WET_SCAN = 1
        DRY_SCAN = 0
        
        STEP_SIZE = 15
        NUM_OF_SPECTRA_PER_POS = 3
        
        WAVEBAND_INDEX = 0
        
        START_OF_BAND = 557
        END_OF_BAND = 563
        
        # Initialising spectromter
        self.move_spectrometer_head()
        self.sleep(2)
        
        # Setting the positions of the optical channels - channels 1, 2 and 3
        self.optical_channel_define(CHANNEL_0, LEFT_EDGE_0, RIGHT_EDGE_0)
                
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
        
        self.sleep(5)
        
        # Performs a spatial spectrometer scan within a pre-defined channel region.
        self.scan_spectrometer_channel(CHANNEL_0, DRY_SCAN, STEP_SIZE, NUM_OF_SPECTRA_PER_POS)
        
        self.delay(SPSC_DELAY_TIME)
        
        # Performs a spatial spectrometer scan within a pre-defined channel region.
        self.scan_spectrometer_channel(CHANNEL_1, DRY_SCAN, STEP_SIZE, NUM_OF_SPECTRA_PER_POS)
        
        self.delay(SPSC_DELAY_TIME)
        
        # Performs a spatial spectrometer scan within a pre-defined channel region.
        self.scan_spectrometer_channel(CHANNEL_2, DRY_SCAN, STEP_SIZE, NUM_OF_SPECTRA_PER_POS)
        
        self.delay(SPSC_DELAY_TIME)
        
        # Performs a spatial spectrometer scan within a pre-defined channel region.
        self.scan_spectrometer_channel(CHANNEL_3, DRY_SCAN, STEP_SIZE, NUM_OF_SPECTRA_PER_POS)
        
        # Turn on the LEDs on the strip to simulate fluoroscence in sample.
        self._turn_on_varying_intensity_sample_leds(led_varying_intensity)
        
        self.delay()
        
        # Performs a spatial spectrometer scan within a pre-defined channel region.
        self.scan_spectrometer_channel(CHANNEL_0, WET_SCAN, STEP_SIZE, NUM_OF_SPECTRA_PER_POS)
        
        self.delay(SPSC_DELAY_TIME)
        
        # Performs a spatial spectrometer scan within a pre-defined channel region.
        self.scan_spectrometer_channel(CHANNEL_1, WET_SCAN, STEP_SIZE, NUM_OF_SPECTRA_PER_POS)
        
        self.delay(SPSC_DELAY_TIME)
        
        # Performs a spatial spectrometer scan within a pre-defined channel region.
        self.scan_spectrometer_channel(CHANNEL_2, WET_SCAN, STEP_SIZE, NUM_OF_SPECTRA_PER_POS)
        
        self.delay(SPSC_DELAY_TIME)
        
        # Performs a spatial spectrometer scan within a pre-defined channel region.
        self.scan_spectrometer_channel(CHANNEL_3, WET_SCAN, STEP_SIZE, NUM_OF_SPECTRA_PER_POS)
        
        self.delay(SPSC_DELAY_TIME)
        
        self._turn_off_leds()
        
        # Running QOS command and calculations for channel 1
        output = self.quantify_optical_signal(CHANNEL_0, WAVEBAND_INDEX, START_OF_BAND, END_OF_BAND, OPERATION_AVG_WITH_PEAK)
        
        assert output, 'ERROR: QOS command failed.'
        
        [_, _, _, _, QOS_value_uut_0] = self.return_qos_calculations_params(output)

        # Running QOS command and calculations for channel 1
        output = self.quantify_optical_signal(CHANNEL_1, WAVEBAND_INDEX, START_OF_BAND, END_OF_BAND, OPERATION_AVG_WITH_PEAK)
        
        assert output, 'ERROR: QOS command failed.'
        
        [_, _, _, _, QOS_value_uut_1] = self.return_qos_calculations_params(output)
        
        # Running QOS command and calculations for channel 2
        output = self.quantify_optical_signal(CHANNEL_2, WAVEBAND_INDEX, START_OF_BAND, END_OF_BAND, OPERATION_AVG_WITH_PEAK)
        
        assert output, 'ERROR: QOS command failed.'
        
        [_, _, _, _, QOS_value_uut_2] = self.return_qos_calculations_params(output)
        
        # Running QOS command and calculations for channel 3
        output = self.quantify_optical_signal(CHANNEL_3, WAVEBAND_INDEX, START_OF_BAND, END_OF_BAND, OPERATION_AVG_WITH_PEAK)
        
        assert output, 'ERROR: QOS command failed.'
        
        [_, _, _, _, QOS_value_uut_3] = self.return_qos_calculations_params(output)
        
        return [QOS_value_uut_3, QOS_value_uut_2, QOS_value_uut_1, QOS_value_uut_0]
        
        
    def test_calibrate_COVID_strip_leds(self):
        ''' 
            This test calibrates the on strip LEDs for a Covid Assay test
            to get a consistent optical signal at all channels.

        '''
                
        self.logging.info(
            '*** Test Start: Calibrating on strip LEDs for Covid - channels 0, 1, 2 and 3.')
        
        QOS_and_LED_lst = []
        QOS_lst = []
        LED_lst = []
        
        led = LED_START
        
        while led <= LED_END:
            led_varying_intensity = [led, led, led, led]
        
            QOS_values = self.running_QOS_sequence(led_varying_intensity)
            
            led_varying_intensity.extend(QOS_values)
            QOS_and_LED_lst.append(led_varying_intensity)
            LED_lst.append(led_varying_intensity)
            QOS_lst.append(QOS_values)
            
            led += LED_STEP_SIZE
            
        self.write_out_csv_file(QOS_and_LED_lst, FILENAME)
        
        LED_calibration_list, LED_low_calibration_list = self.get_LED_intensity_values(QOS_lst, LED_lst)
        
        self.logging.info('LED Calibration list: {}'.format(LED_calibration_list))
        self.logging.info('LED Low Calibration list: {}'.format(LED_low_calibration_list))
        
        assert 0 not in LED_calibration_list and 0 not in LED_low_calibration_list, "ERROR: Failed to calibrate on strip LEDs."
        
        self.logging.info('Update of {} file requested'.format(PER_UUT_CONFIG))
        
        # Update uut_config.ini file with the white value - here we take the second lowest value to be certain
        self._update_ini_file(LED_calibration_list, LED_low_calibration_list)
        
        self.logging.info(
            '*** Test Complete: Calibrating on strip LEDs for Covid - channels 0, 1, 2 and 3.')
