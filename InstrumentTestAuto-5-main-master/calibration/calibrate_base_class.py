'''
Created on 5 Oct 2021

@author: NickHolt
'''
from __future__ import absolute_import
import os
import time

from framework.GPIO.strip_ctrl import StripCtrl
from framework.GPIO.gpio_constants import LED_PIN_RANGE
from .ini_file_interface import ini_file_updater
from framework.inr.base_test_inr import BaseTestInr



class CalibrateInrBase(ini_file_updater, BaseTestInr):
    strip = StripCtrl()
    REVISED_CI_BOARD = "REVISED_CI_BOARD" in os.environ
    
    def setup(self):
        ini_file_updater.setup(self)
        self.logging.debug("CalibrateInrBase.setup()")
        BaseTestInr.setup(self)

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
            time.sleep(sleep)
    
    
    def _wait_for_measurement_state_idle(self):
        self.wait_for_serial_output("LOG: MEAS_STATE_IDLE")
    
    
    def _set_scan_window(self, left_edge, right_edge, channel=0):
        assert isinstance(left_edge, int), "_set_scan_window:: Given Left Edge is invalid type " + str(type(left_edge))
        assert isinstance(right_edge, int), "_set_scan_window:: Given Right Edge is invalid type " + str(type(right_edge))
        assert left_edge < right_edge, "_set_scan_window:: Right Edge is less than or the same as the Left Edge"
        assert channel in range(4), "_set_scan_window:: Invalid Channel : {}".format(channel)
        
        wait_for = "TYPE:OCCONFIG, STATUS:OK_STATUS, PAYLOAD:{Optical Chanel"
        self.wait_for_serial_output(wait_for,
                                    wrapped_command="INS OCCONFIG {} {} {}".format(channel, left_edge, right_edge)
                                    )
        
        self._wait_for_measurement_state_idle()
    
    
    def _update_ini_file(self, white_value, initial_drop=None):
        """
        Updates uut_config.ini file in the UUT with the appropriate white values for
        optical signals for Immuno assay testing.
        Args:
            LED_calibration_lst     : Upper values for each channel
            LED_low_calibration_lst : Lower values for each channel
        Returns:
            None
        """
        self.uut_config_read()
        
        DIGIPOT_VALUES = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30, 31, 32, 33, 34, 35, 36, 37, 38, 39, 40, 41, 42, 43, 44, 45, 46, 47, 48]
        LOWER_INR_TIMES = [3.0, 0.046, 0.012, 0.485, 0.466, 0.455, 0.451, 0.456, 0.468, 0.488, 0.516, 0.551, 0.595, 0.057, 0.115, 0.01, 0.464, 0.076, 0.237, 0.393, 0.344, 0.428, 0.211, 0.636, 0.348, 0.209, 0.371, 0.236, 0.486, 0.297, 0.564, 0.553, 0.35, 0.435, 0.437, 0.357, 0.398, 0.468, 0.371, 0.401, 0.451, 0.268, 0.275, 0.307, 0.372, 0.397, 0.376, 0.45]
        LOWER_INR_TC188 = [0.1, 0.046, 0.012, 0.185, 0.166, 0.155, 0.151, 0.156, 0.168, 0.188, 0.216, 0.251, 0.295, 0.031, 0.061, 0.005, 0.249, 0.043, 0.136, 0.226, 0.21, 0.261, 0.136, 0.41, 0.236, 0.142, 0.251, 0.166, 0.343, 0.21, 0.413, 0.404, 0.264, 0.328, 0.33, 0.269, 0.3, 0.353, 0.28, 0.303, 0.34, 0.202, 0.208, 0.232, 0.281, 0.3, 0.284, 0.339]
        LOWER_INR_TIMES_INSIDE_PERMITTED_LIMITS = [0.1, 0.046, 0.012, 0.185, 0.166, 0.155, 0.151, 0.156, 0.168, 0.188, 0.216, 0.251, 0.295, 0.031, 0.061, 0.005, 0.249, 0.043, 0.136, 0.226, 0.21, 0.261, 0.136, 0.41, 0.236, 0.142, 0.251, 0.166, 0.343, 0.21, 0.413, 0.404, 0.264, 0.328, 0.33, 0.269, 0.3, 0.353, 0.28, 0.303, 0.34, 0.202, 0.208, 0.232, 0.281, 0.3, 0.284, 0.339]
        MIDDLE_INR_TIMES = [5.0, 1.128, 1.215, 1.246, 1.285, 1.332, 1.386, 1.449, 1.519, 1.597, 1.683, 1.776, 1.878, 1.878, 0.177, 0.353, 0.029, 1.428, 0.226, 0.706, 1.172, 0.994, 1.235, 0.587, 1.774, 0.938, 0.563, 1.001, 0.613, 1.263, 0.773, 1.417, 1.389, 0.851, 1.057, 1.062, 0.916, 1.023, 1.202, 1.007, 1.089, 1.224, 0.769, 0.789, 0.882, 1.067, 1.204, 1.138, 1.361]
        LONG_INR_TIMES = [5.0, 3.0, 3.0, 3.0, 3.0, 3.0, 3.0, 3.0, 3.0, 4.0, 4.0, 3.0, 3.031, 0.146, 0.291, 0.024, 1.177, 0.399, 1.246, 2.068, 1.266, 1.573, 1.114, 3.364, 1.964, 1.18, 2.096, 1.567, 3.228, 1.976, 3.916, 3.837, 2.221, 2.759, 2.772, 2.903, 3.241, 3.809, 2.451, 2.65, 2.978, 1.724, 1.769, 1.977, 2.392, 2.414, 2.282, 2.73]
        
        DIGIPOT_VALUES_T17000 = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24]
        LOWER_INR_TIMES_T17000 = [0.1, 0.1, 0.1, 0.3, 0.3, 0.3, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.0, 0.1, 0.0, 0.4, 0.054, 0.168, 0.279, 0.223, 0.277, 8.707, 26.293]
        
        DIGIPOT_VALUES_SPIKE_AVERAGE = [1, 2, 3, 4, 5, 6, 7, 8, 13, 9, 17, 10, 20, 11, 22, 12, 24, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30, 31, 32, 33, 34, 35, 36, 37, 38, 39, 40, 41, 42, 43, 44, 45, 46, 47, 48]
        LOWER_INR_TIMES_SPIKE_AVERAGE = [3.0, 0.046, 0.012, 0.485, 0.466, 0.455, 0.451, 0.456, 0.468, 0.2, 0.488, 0.2, 0.516, 0.2, 0.551, 0.2, 0.595, 0.2, 0.057, 0.115, 0.01, 0.464, 0.076, 0.237, 0.393, 0.344, 0.428, 0.211, 0.636, 0.348, 0.209, 0.371, 0.236, 0.486, 0.297, 0.564, 0.553, 0.35, 0.435, 0.437, 0.357, 0.398, 0.468, 0.371, 0.401, 0.451, 0.268, 0.275, 0.307, 0.372, 0.397, 0.376, 0.45]
        
        DIGIPOT_VALUES_SPIKE = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 35, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30, 31, 32, 33, 34, 35, 36, 37, 38, 39, 40, 41, 42, 43, 44, 45, 46, 47, 48]
        LOWER_INR_TIMES_SPIKE = [3.0, 0.046, 0.012, 0.485, 0.466, 0.455, 0.451, 0.456, 0.468, 0.488, 0.516, 0.1, 0.551, 0.595, 0.057, 0.115, 0.01, 0.464, 0.076, 0.237, 0.393, 0.344, 0.428, 0.211, 0.636, 0.348, 0.209, 0.371, 0.236, 0.486, 0.297, 0.564, 0.553, 0.35, 0.435, 0.437, 0.357, 0.398, 0.468, 0.371, 0.401, 0.451, 0.268, 0.275, 0.307, 0.372, 0.397, 0.376, 0.45]
        
        self.cfg_field_update("INR_CONSTANTS", "WHITE_VALUE", "{}".format(white_value))
        
        if initial_drop is not None:
            self.cfg_field_update("INR_CONSTANTS", "LED_INITIAL_DROP", "{}".format(initial_drop))
            
        
        if self.REVISED_CI_BOARD:
            self.cfg_field_update("INR_CONSTANTS", "DIGIPOT_VALUES", "{}".format(DIGIPOT_VALUES))
            self.cfg_field_update("INR_CONSTANTS", "LOWER_INR_TIMES", "{}".format(LOWER_INR_TIMES))
            self.cfg_field_update("INR_CONSTANTS", "LOWER_INR_TC188", "{}".format(LOWER_INR_TC188))
            self.cfg_field_update("INR_CONSTANTS", "LOWER_INR_TIMES_INSIDE_PERMITTED_LIMITS", "{}".format(LOWER_INR_TIMES_INSIDE_PERMITTED_LIMITS))
            self.cfg_field_update("INR_CONSTANTS", "MIDDLE_INR_TIMES", "{}".format(MIDDLE_INR_TIMES))
            self.cfg_field_update("INR_CONSTANTS", "LONG_INR_TIMES", "{}".format(LONG_INR_TIMES))
            self.cfg_field_update("INR_CONSTANTS", "DIGIPOT_VALUES_T17000", "{}".format(DIGIPOT_VALUES_T17000))
            self.cfg_field_update("INR_CONSTANTS", "LOWER_INR_TIMES_T17000", "{}".format(LOWER_INR_TIMES_T17000))
            self.cfg_field_update("INR_CONSTANTS", "DIGIPOT_VALUES_SPIKE_AVERAGE", "{}".format(DIGIPOT_VALUES_SPIKE_AVERAGE))
            self.cfg_field_update("INR_CONSTANTS", "LOWER_INR_TIMES_SPIKE_AVERAGE", "{}".format(LOWER_INR_TIMES_SPIKE_AVERAGE))
            self.cfg_field_update("INR_CONSTANTS", "DIGIPOT_VALUES_SPIKE", "{}".format(DIGIPOT_VALUES_SPIKE))
            self.cfg_field_update("INR_CONSTANTS", "LOWER_INR_TIMES_SPIKE", "{}".format(LOWER_INR_TIMES_SPIKE))
        
        self.uut_config_write()

if __name__ == '__main__':
    pass
