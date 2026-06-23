'''
Created on 23 Aug 2018

@author: NHO
'''
from __future__ import absolute_import

import six.moves.configparser
import six
if six.PY2:
    from StringIO import StringIO

from framework.assay_general.Serial_Output import SerialOutput
from framework.test.test import BaseTestCase


class OpticalCalValues(SerialOutput):
    '''
        This class extends the cleaned serial output from the "ins optical_cal_values_print"
        command and makes the various fields and data available for query.
    '''
    def __init__(self):
        super(OpticalCalValues, self).__init__("")
        self.optical_cal_section = "OPTICAL_CAL_VALUES"
        self.optical_cal_values = None
    
    
    def read_opt_cal_values(self):
        optical_cal_data = BaseTestCase.wait_for_serial_output("MEAS_STATE",
                                                               timeout=15,
                                                               wrapped_command="ins optical_cal_values_print")
        
        self.serial_string = self.clean_serial_output(optical_cal_data)
        self.optical_cal_values = self._convert_optical_cal_values_to_config()
    
    
    def _convert_optical_cal_values_to_config(self):
        self.serial_string = self.serial_string.replace(", ", "\r\n").split("Optical Calibration Values:\n")[1].split("\n}}")[0]
        self.serial_string = "[" + self.optical_cal_section + "]\n" + self.serial_string
                
        self.logging.debug("Converted Optical Cal Values Output is:\n\n{}".format(self.serial_string))
        
        cp = six.moves.configparser.RawConfigParser()
        if six.PY2:
            cp.readfp(StringIO(self.serial_string))
        else:
            cp.read_string(self.serial_string)
        return cp
    
    
    @property
    def device_serial_number(self):
        return self.optical_cal_values.get(self.optical_cal_section, "instrumentSerialNumber")

    @property
    def device_eeprom_version(self):
        return self.optical_cal_values.getint(self.optical_cal_section, "eepromFileVersion")

    @property
    def device_hw_version(self):
        return self.optical_cal_values.get(self.optical_cal_section, "hardwareVersion")

    @property
    def device_platform_version(self):
        return self.optical_cal_values.get(self.optical_cal_section, "platformVersion")

    @property
    def device_batch(self):
        return self.optical_cal_values.get(self.optical_cal_section, "batchId")

    @property
    def device_manufactured_date(self):
        return self.optical_cal_values.get(self.optical_cal_section, "manufacturedDate")

    @property
    def device_manufactured_location(self):
        return self.optical_cal_values.get(self.optical_cal_section, "manufacturedLocation")

    @property
    def device_htr_cal_slope(self):
        return self.optical_cal_values.getfloat(self.optical_cal_section, "heaterCalSlope")

    @property
    def device_htr_intercept_cal(self):
        return self.optical_cal_values.getfloat(self.optical_cal_section, "heaterInterceptCal")

    @property
    def device_hct_cyan_start(self):
        return self.optical_cal_values.getint(self.optical_cal_section, "hctCyanStartPosition")

    @property
    def device_hct_cyan_stop(self):
        return self.optical_cal_values.getint(self.optical_cal_section, "hctCyanStopPosition")

    @property
    def device_hct_cyan_cal_min(self):
        return self.optical_cal_values.getfloat(self.optical_cal_section, "hctCyanCalibrationMinValue")

    @property
    def device_hct_cyan_cal_max(self):
        return self.optical_cal_values.getfloat(self.optical_cal_section, "hctCyanCalibrationMaxValue")

    @property
    def device_hct_ir_start(self):
        return self.optical_cal_values.getint(self.optical_cal_section, "hctIrStartPosition")

    @property
    def device_hct_ir_stop(self):
        return self.optical_cal_values.getint(self.optical_cal_section, "hctIrStopPosition")

    @property
    def device_hct_ir_cal_min(self):
        return self.optical_cal_values.getfloat(self.optical_cal_section, "hctIrCalibrationMinValue")

    @property
    def device_hct_ir_cal_max(self):
        return self.optical_cal_values.getfloat(self.optical_cal_section, "hctIrCalibrationMaxValue")

    @property
    def device_hct_red_start(self):
        return self.optical_cal_values.getint(self.optical_cal_section, "hctRedStartPosition")

    @property
    def device_hct_red_stop(self):
        return self.optical_cal_values.getint(self.optical_cal_section, "hctRedStopPosition")

    @property
    def device_hct_red_cal_min(self):
        return self.optical_cal_values.getfloat(self.optical_cal_section, "hctRedCalibrationMinValue")

    @property
    def device_hct_red_cal_max(self):
        return self.optical_cal_values.getfloat(self.optical_cal_section, "hctRedCalibrationMaxValue")

    @property
    def device_plaque_start(self):
        return self.optical_cal_values.getint(self.optical_cal_section, "plaqueStartPosition")

    @property
    def device_plaque_stop(self):
        return self.optical_cal_values.getint(self.optical_cal_section, "plaqueStopPosition")

    @property
    def device_plaque_cal(self):
        return self.optical_cal_values.getint(self.optical_cal_section, "plaqueCalibrationValue")

    @property
    def device_hct_slope(self):
        return self.optical_cal_values.getfloat(self.optical_cal_section, "opticalHctSlope")

    @property
    def device_hct_intercept(self):
        return self.optical_cal_values.getfloat(self.optical_cal_section, "opticalHctIntercept")

    @property
    def device_sd_formatted(self):
        return self.optical_cal_values.getint(self.optical_cal_section, "sdCardFormatted")

    @property
    def device_spectro_st_result(self):
        return self.optical_cal_values.getint(self.optical_cal_section, "spectrometerSelfTestResult")

    @property
    def device_ohct_st_result(self):
        return self.optical_cal_values.getint(self.optical_cal_section, "hctSelfTestResult")
