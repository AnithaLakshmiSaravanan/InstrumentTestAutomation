'''
Calibrating the LEDs on an Immuno assay strip to get
a consistent optical signal at all channels.

Created on 19th November 2019
Updated on 12th January  2021

@author: TP / NH

Check API implementation

Ref: 8256 0596 Embedded Application APIs

'''

from __future__ import absolute_import
import os

from framework.GPIO.gpio_constants import LED_PIN_RANGE
from framework.immuno.immuno_constants import OPERATION_AVG_WITH_PEAK
from framework.GPIO.strip_ctrl import StripCtrl
from framework.immuno.base_test_immuno import BaseTestImmuno
from .ini_file_interface import ini_file_updater


class CalibrateImmunoLeds(BaseTestImmuno):
    strip = StripCtrl()
    
    
    def config_calibration_params(self):
        self.CHANNEL_EDGES = []
        
        self.LED_START = 26
        self.LED_END = 254
        self.LED_STEP_SIZE = 1
        
        self.SPSC_DELAY_TIME = 500 # In milliseconds
        self.OPTICAL_HIGH_SIGNAL_LOW = 8000
        self.OPTICAL_HIGH_SIGNAL_HIGH = 13000
        
        self.OPTICAL_LOW_SIGNAL_LOW = 500
        self.OPTICAL_LOW_SIGNAL_HIGH = 6000
        
        WORKSPACE = os.environ["WORKSPACE"]
        self.FILENAME = os.path.join(WORKSPACE, 'QOS_and_LED_immuno_cal_values.csv')
        
        self.WHITE_VALUE_STR = 'WHITE_VALUE_{}'
        self.WHITE_VALUE_LOW_STR = 'WHITE_VALUE_LOW_{}'
        
        self.LEDS = list(range(4))
        
        self.INDEX = []
        self.INT_TIME = []
        self.EX_TIME = []
        
        self.DELAY_TIME = 2000
        self.EXCITATION_MODE = 2
        
        self.WAVELENGTH_MIN = 500
        self.WAVELENGTH_MAX = 550
        
        self.NUM_OF_SPECTRA_PER_POS = 1
        
        self.START_OF_BAND = 525
        self.END_OF_BAND = 540

    
    def setup(self):
        self.ini_file_updater = ini_file_updater()
        self.ini_file_updater.setup()
        self.config_calibration_params()
    
    
    def __led_key(self, led):
        return "LED{}".format(led)

    
    @classmethod
    def setup_class(cls):
        cls._reset_all_leds()
        super(CalibrateImmunoLeds, cls).setup_class(assay="immuno")
        assert cls.disable_led_check(), "LED check must be disabled"

    
    @classmethod
    def teardown_class(cls):
        cls._reset_all_leds()
        cls.heater_post_check = False
        super(CalibrateImmunoLeds, cls).teardown_class(format_sd=False)
    
    
    @classmethod
    def _reset_all_leds(cls):
        cls.strip.write_pot(LED_PIN_RANGE[0], 0)
        cls.strip.write_pot(LED_PIN_RANGE[1], 0)
        cls.strip.write_pot(LED_PIN_RANGE[2], 0)
        cls.strip.write_pot(LED_PIN_RANGE[3], 0)
    
    
    @classmethod
    def _set_led_level(cls, led=0, lvl=0, sleep=None):
        if led in range(4):
            cls.strip.write_pot(LED_PIN_RANGE[led], lvl)
        
        if sleep is not None:
            cls.sleep(sleep)
    
    
    def _update_ini_file(self, LED_calibration_lst, LED_low_calibration_lst):
        """
        Updates uut_config.ini file in the UUT with the appropriate white values for
        optical signals for Immuno assay testing.
        Args:
            LED_calibration_lst     : Upper values for each channel
            LED_low_calibration_lst : Lower values for each channel
        Returns:
            None
        """
        self.ini_file_updater.uut_config_read()
        
        for led in self.LEDS:
            channel = len(self.LEDS) - led -1
            white_value = LED_calibration_lst[channel]
            white_value_low = LED_low_calibration_lst[channel]
            
            self.ini_file_updater.cfg_field_update("IMMUNO_CONSTANTS", self.WHITE_VALUE_STR.format(led), "{}".format(white_value))
            self.ini_file_updater.cfg_field_update("IMMUNO_CONSTANTS", self.WHITE_VALUE_LOW_STR.format(led), "{}".format(white_value_low))
        
        self.ini_file_updater.uut_config_write()
    
    
    def define_the_channels_and_scan_params(self):
        assert len(self.INDEX) == len(self.INT_TIME), "INDEX and INT_TIME are not the same size"
        assert len(self.INDEX) == len(self.EX_TIME), "INDEX  and EX_TIME are not the same size"
        
        for channel in self.LEDS:
            # Setting the positions of the optical channels - channels 1, 2 and 3
            self.optical_channel_define(channel, self.CHANNEL_EDGES[channel][0], self.CHANNEL_EDGES[channel][1])
            self.sleep(.5)
        
        for idx, channel in enumerate(self.INDEX):
            # Define the spectrometer parameters used for each measurement at a given scanning position
            # During the spatial spectrometer scan.
            self.spectrometer_scan_measurement_parameters(channel, self.INT_TIME[idx], self.DELAY_TIME,
                                                          self.EX_TIME[idx], self.EXCITATION_MODE,
                                                          self.WAVELENGTH_MIN, self.WAVELENGTH_MAX)
        
    
    def running_QOS_sequence(self, led_varying_intensity):
        QOS_value_uut = [0.0, 0.0, 0.0, 0.0]
        for channel in range(4):
            QOS_value_uut[channel] = self.run_channel_QOS_sequence(channel, led_varying_intensity)
        
        return [QOS_value_uut[3], QOS_value_uut[2], QOS_value_uut[1], QOS_value_uut[0]]
    
    
    def run_channel_QOS_sequence(self, channel, led_varying_intensity):
        WET_SCAN = 1
        DRY_SCAN = 0
        
        STEP_SIZE = 15
        
        WAVEBAND_INDEX = 0
        
        self._set_led_level(3-channel, 0)
        
        # Initialising spectrometer
        self.move_spectrometer_head()
        self.sleep(0.5)
        
        # Performs a spatial spectrometer scan within a pre-defined channel region.
        self.scan_spectrometer_channel(channel, DRY_SCAN, STEP_SIZE, self.NUM_OF_SPECTRA_PER_POS)
        self.sleep(2)
        
        # Turn on the LEDs on the strip to simulate fluoroscence in sample.
        self._set_led_level(3-channel, led_varying_intensity)
        self.sleep(1)
        
        # Performs a spatial spectrometer scan within a pre-defined channel region.
        self.scan_spectrometer_channel(channel, WET_SCAN, STEP_SIZE, self.NUM_OF_SPECTRA_PER_POS)
        self._set_led_level(3-channel, 0)
        self.sleep(2)
        
        
        # Running QOS command and calculations for channel 1
        output = self.quantify_optical_signal(channel, WAVEBAND_INDEX, self.START_OF_BAND,
                                              self.END_OF_BAND, OPERATION_AVG_WITH_PEAK)
        
        assert output, 'ERROR: QOS command failed.'
        [_, _, _, _, QOS_value_uut] = self.return_qos_calculations_params(output)

        
        return QOS_value_uut
    
    
    def _get_the_ideal_target_range(self, low, high):
        half_tolerance_range = (high - low) / 10
        assert half_tolerance_range > 0, "_get_the_ideal_target_range:: the low and high range values appear to be inverted"
        centre_point = (low+high) / 2
        
        ideal_target_low = centre_point - half_tolerance_range
        ideal_target_high = centre_point + half_tolerance_range
        
        return [ideal_target_low, ideal_target_high], centre_point
    
    
    @staticmethod
    def _record_best_yet(test_point, QOS_value, offset_from_centre):
        by = {}
        by["led_level"] = test_point
        by["QOS_value"] = QOS_value
        by["offset_from_centre"] = offset_from_centre
        return by
    
    
    def _print_channel_qos_values_searched(self, signalId, channel, search_results):
        self.logging.info(" ")
        self.logging.info("These were the {} search values for LED {}:".format(signalId, 3 - channel))
        for result in search_results[channel]:
            try:
                self.logging.info("  - LED Level: {0:3d}  QOS Value: {1:.1f}".format(result[0], result[1]))
            except ValueError:
                self.logging.info("  - LED Level: {0}  QOS Value: {1}".format(result[0], result[1]))
                
        self.logging.info(" ")
    
    
    def find_low_intensity_levels(self):
        led_cal_list, search_results =  self.binary_search_led_values("LOW", self.OPTICAL_LOW_SIGNAL_LOW, self.OPTICAL_LOW_SIGNAL_HIGH)
        
        return led_cal_list, search_results
        
    
    
    def find_high_intensity_levels(self):
        led_cal_list, search_results =  self.binary_search_led_values("HIGH", self.OPTICAL_HIGH_SIGNAL_LOW, self.OPTICAL_HIGH_SIGNAL_HIGH)
        
        return led_cal_list, search_results
    
    
    def binary_search_led_values(self, signalId, optical_signal_low, optical_signal_high):
        ideal_target, centre_point = self._get_the_ideal_target_range(optical_signal_low,
                                                                      optical_signal_high)
        
        self.logging.info("binary_search_led_values:: centre: {:f} ideal target: [{:.1f}, {:.1f}]".format(centre_point,
                                                                                                          ideal_target[0],
                                                                                                          ideal_target[1]))
        
        calibration_list = [ 0, 0, 0, 0]
        search_results = []
        
        for channel in range(4):
            best_yet = { "led_level": None, "QOS_value":None, "offset_from_centre":None }
            channel_results = []
            low = self.LED_START
            high = self.LED_END
            test_point = (low + high) // 2
            
            search_finished = False
            while not search_finished:
                QOS_value_uut = self.run_channel_QOS_sequence(channel, test_point)
                offset_from_centre = abs(centre_point - QOS_value_uut)
                channel_results.append([test_point, QOS_value_uut])
                
                self.logging.info("  - LED Level: {0:3d}  QOS Value: {1:.1f}".format(test_point, QOS_value_uut))
                
                if optical_signal_low  < QOS_value_uut < optical_signal_high:
                    if ideal_target[0] < QOS_value_uut < ideal_target[1]:
                        best_yet = CalibrateImmunoLeds._record_best_yet(test_point, QOS_value_uut, offset_from_centre)
                        search_finished = True
                        
                    # determine of this is the best value we have yet
                    elif (best_yet["led_level"] is None) or (offset_from_centre < best_yet["offset_from_centre"]):
                        best_yet = CalibrateImmunoLeds._record_best_yet(test_point, QOS_value_uut, offset_from_centre)
                
                
                if test_point in [low, high]:
                    search_finished = True
                
                if not search_finished:
                    if QOS_value_uut < centre_point:
                        low = test_point
                        xtra = (low + high) % 2
                        test_point = (low + high + xtra) // 2
                    else:
                        high = test_point
                        test_point = (low + high) // 2
            
            search_results.append(channel_results)
            
            self.logging.info("{} Signal Calibration point for LED {:d} is {:d} (QOS: {:.1f})".format(signalId,
                                                                                                      3 - channel,
                                                                                                      (best_yet["led_level"] or 0),
                                                                                                      (best_yet["QOS_value"] or 0.0)))
            calibration_list[3-channel] = best_yet["led_level"]
        
        return calibration_list, search_results
    
    
    def test_calibrate_strip_leds(self):
        ''' 
            This test calibrates the on strip LEDs for an Immuno Assay test
            to get a consistent optical signal at all channels.

        '''
                
        self.logging.info(
            '*** Test Start: Calibrating on strip LEDs for Immuno - channels 0, 1, 2 and 3.')
        
        self.define_the_channels_and_scan_params()
        
        LED_low_calibration_list, low_cal_search_results = self.find_low_intensity_levels()
        LED_calibration_list, high_cal_search_results = self.find_high_intensity_levels()
        
        self.logging.info('LED Calibration list: {}'.format(LED_calibration_list))
        self.logging.info('LED Low Calibration list: {}'.format(LED_low_calibration_list))
        
        for channel in range(4):
            self._print_channel_qos_values_searched("LOW", channel, low_cal_search_results)
            self._print_channel_qos_values_searched("HIGH", channel, high_cal_search_results)
        
        assert None not in LED_low_calibration_list, ("Failed to Calibrate the LOW Optical Signal settings"
            "LED low calibration list was {}".format(LED_low_calibration_list))
        assert None not in LED_calibration_list, ("Failed to Calibrate the HIGH Optical Signal settings"
            "LED high calibration list was {}".format(LED_calibration_list))
        
        self.logging.info('Updating the local UUT Specific Configuration file')
        
        # Update uut_config.ini file with the white value - here we take the second lowest value to be certain
        self._update_ini_file(LED_calibration_list, LED_low_calibration_list)
        
        self.logging.info(
            '*** Test Complete: Calibrating on strip LEDs for Immuno - channels 0, 1, 2 and 3.')
