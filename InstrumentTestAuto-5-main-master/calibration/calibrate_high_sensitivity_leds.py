'''
Calibrating the LEDs on an Immuno assay strip to get
a consistent optical signal at all channels.

Check API implementation

Ref: 8256 0596 Embedded Application APIs

'''

from __future__ import absolute_import
import os
import re
from ast import literal_eval
import numpy as np

from framework.GPIO.gpio_constants import LED_PIN_RANGE
from framework.GPIO.strip_ctrl import StripCtrl
from framework.immuno.immuno_constants import OPERATION_AVG_WITH_PEAK
from framework.immuno.base_test_immuno import BaseTestImmuno
from .ini_file_interface import ini_file_updater


class Binary_Chop:
    def __init__(self):
        self.too_low = False
        self.too_high = False
    
    
    def values_via_bisection(self, bottom, top):
        self.too_low = True
        while True:
            if self.too_high:
                self.too_high = False
                next_value = (bottom + top) // 2
                if next_value == top:
                    break
                
            
            elif self.too_low:
                self.too_low = False
                next_value = (bottom + top + 1) // 2
                if next_value == bottom:
                    break
                
            
            else:
                break
            
            yield next_value
            
            if self.too_high:
                top = next_value
            elif self.too_low:
                bottom = next_value


class CalibrateHighSensitivityLeds(BaseTestImmuno):
    strip = StripCtrl()
    
    
    def config_calibration_params(self):
        self.ASSAY_CHANNELS = [(2260, 3311),
                               (2322, 2399),
                               (3162, 3239)]
        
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
        
        self.WAVELENGTH_BANDS = []
        
        self.DRY_SCAN_USED = True
        
        self.QOS_OPERATION = OPERATION_AVG_WITH_PEAK

    
    def setup(self):
        super(CalibrateHighSensitivityLeds, self).setup()
        self.ini_file_updater = ini_file_updater()
        self.ini_file_updater.setup()
        self.config_calibration_params()
        self.ideal_target = [None, None]
        self.centre_point = None
        self.full_spdg_data = {}
    
    @classmethod
    def setup_class(cls):
        cls._reset_all_leds()
        super(CalibrateHighSensitivityLeds, cls).setup_class(assay="immuno")
        assert cls.disable_led_check(), "LED check must be disabled"

    @classmethod
    def teardown_class(cls):
        cls._reset_all_leds()
        cls.heater_post_check = False
        super(CalibrateHighSensitivityLeds, cls).teardown_class(format_sd=False)
    
    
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


    def get_waveband_csv_slice(self, csv, waveband, start=500, stop=702, step=2):
        assert any((isinstance(waveband, list),
                    isinstance(waveband, tuple))), "waveband is an incorrect type {}".format(type(waveband))
        assert all((start <= waveband[0] <= stop,
                    start <= waveband[1] <= stop)), "Requested waveband of {} is beyond the scan range of {}-{}".format(waveband,
                                                                                                                        start,
                                                                                                                        stop)
        assert waveband[0] <= waveband[1], "Invalid Waveband range requested {}".format(waveband)
        
        wb_start_idx = 0 if waveband[0]+1-step <= start else len(list(range(start, waveband[0]+1-step, step)))
        # +1 in case the requested Waveband[1] is "Odd"
        wb_end_idx = len(list(range(start, stop, step))) if waveband[1] >= stop else len(list(range(start, waveband[1] , step)))
        return csv[wb_start_idx:wb_end_idx+1]


    def get_channel_marker(self, spdg_data=[]):
        a = np.array(spdg_data[:])
        return ((a.max() // 1000) + 1) * 1000
    
    
    def run_channel_QOS_sequence(self, channel, start=None, stop=None, offset=None, dry_scan_not_used=None):
        QOS_values = []
        
        for wbIndex, band in enumerate(self.WAVELENGTH_BANDS):
            output = self.quantify_optical_signal(channel, wbIndex, band[0], band[1], self.QOS_OPERATION,
                                                  start, stop, offset, dry_scan_not_used)
            
            assert output, 'ERROR: QOS command failed.'
            [_, _, _, QOS_value_uut] = self.return_qos_calculations_params(output)
            
            QOS_values.append(QOS_value_uut)
        
        return QOS_values
    
    
    @staticmethod
    def get_activation_leds():
        a = os.getenv("ACTIVATION_LEDS",  "{}".format(list(range(4)))).strip()
        
        m = re.search(r"[0123, ]+", a)
        
        activation_checks = [a.startswith("["),
                             a.endswith("]"),
                             m,
                             False if m is None else "[{}]".format(m.group(0)) == a]
        
        test_a = all(activation_checks)
        test_b = False
        
        if test_a:
            a = literal_eval(a)
            a = list(set(a))
            m = isinstance(a, list)
            further_checks = [m,
                              False if not m else min(a) >= 0,
                              False if not m else max(a) <= 3]
            
            test_b = all(further_checks)
        
        assert all([test_a, test_b]),"ACTIVATION_LEDS isn't a valid list : {}".format(a)
        
        return a
    
    
    @staticmethod
    def get_wavelength_bands():
        a = os.getenv("WAVELENGTH_BANDS",  "[(556, 564), (655, 663), (526,534)]").strip()
        m = re.search(r"(?P<wavebands>\[(?:(?:\s*\(\s*[0-9]+\s*,\s*[0-9]+\s*\)\s*),?)*\])", a)
        errmsg = "The environment variable WAVELENGTH_BANDS has the wrong format"
        
        assert m, errmsg
        
        a = literal_eval(m.group("wavebands"))
        for e in a:
            assert e[0] <= e[1], errmsg
    
        return a
    
    
    def _get_the_ideal_target_range(self, low, high):
        half_tolerance_range = (high - low) / 10
        assert half_tolerance_range > 0, "_get_the_ideal_target_range:: the low and high range values appear to be inverted"
        self.centre_point = (low+high) / 2
        
        ideal_target_low = self.centre_point - half_tolerance_range
        ideal_target_high = self.centre_point + half_tolerance_range
        
        self.ideal_target = [ideal_target_low, ideal_target_high]
    
    
    @staticmethod
    def _record_best_yet(test_point, QOS_value, offset_from_centre):
        by = {}
        by["led_level"] = test_point
        by["QOS_value"] = QOS_value
        by["offset_from_centre"] = offset_from_centre
        return by
    
    
    def check_qos_result(self, test_point, QOS_value_uut, optical_signal_low, optical_signal_high, best_yet=None):
        ideal_result = False
        if best_yet is None:
            best_yet = { "led_level": None, "QOS_value":None, "offset_from_centre":None }
        
        if optical_signal_low  < QOS_value_uut < optical_signal_high:
            # The QOS result is within the required window
            offset_from_centre = abs(self.centre_point - QOS_value_uut)
            
            if self.ideal_target[0] < QOS_value_uut < self.ideal_target[1]:
                # The QOS result is within the 'ideal range'
                best_yet = CalibrateHighSensitivityLeds._record_best_yet(test_point, QOS_value_uut, offset_from_centre)
                ideal_result = True
                
            elif (best_yet["led_level"] is None) or (offset_from_centre < best_yet["offset_from_centre"]):
                # this is the best value we have so far
                best_yet = CalibrateHighSensitivityLeds._record_best_yet(test_point, QOS_value_uut, offset_from_centre)
        
        return ideal_result, best_yet

