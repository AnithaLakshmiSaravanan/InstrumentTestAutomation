'''
Created on 18 Feb 2019

@author: TP

Test to test HCT measurement calculations.

Test verifies 

INRP 110 - The instrument shall calculate the Haematocrit value using the dark, 
Cyan and Infra-Red values both with and without sample and the meter calibration coefficients.

'''
from __future__ import absolute_import
import re
import math

from framework.application import application
from framework.inr.base_test_inr import BaseTestInr
from framework.GPIO.servo_driver import set_OHCT_position

from framework.assay_general.constants import (XMSG_COMMAND_COMPLETE, MEAS_STATE_IDLE,
                                               HCT_OUT_OF_RANGE_FILTER,   # Gives HCT ~ 60%
                                               PLASMA_FILTER)             # Gives HCT ~ 1%



OPTICAL_HCT_SLOPE = 'opticalHctSlope' # Calibration intercept from instrument - C
OPTICAL_HCT_INTERCEPT = 'opticalHctIntercept' # Calibration slope from instrument - K

wait_for = 'CURRENT 5' # String to wait for - Last line in HCT measurement array
tolerance = 2 # Tolerance (%) of the difference between the HCT value from UUT and calculated


class TestInrHctMeasCalc(BaseTestInr):

        
    def _print_optical_values(self):
        '''Function to print optical calibration values to the terminal

        :return: Command String

        '''
        command = 'INS optical_cal_values_print'
        return command
        
        
    def _calc_absorbance(self, voltage_array):
        '''Function to calculate the absorbance 
            
        :param float voltage_array: array of current measured from optical HCT readings
            
        :return: float absorbance: absorbance at Cyan and IR wavelengths
        '''
        # Steps 48 - 55
        # Dark votage - measurement taken of the background
        dark_voltage_cyan = voltage_array[1] - voltage_array[0]
        dark_voltage_IR = voltage_array[2] - voltage_array[0]
        
        # Wet voltage- measurement taken with a filter/sample
        wet_voltage_cyan = voltage_array[4] - voltage_array[3]
        wet_voltage_IR = voltage_array[5] - voltage_array[3]
            
        voltage_ratio_cyan = wet_voltage_cyan/dark_voltage_cyan
        voltage_ratio_IR = wet_voltage_IR/dark_voltage_IR
            
        absorbance_cyan = (-1)*math.log(voltage_ratio_cyan, 10)
        absorbance_IR = (-1)*math.log(voltage_ratio_IR, 10)
        return absorbance_cyan, absorbance_IR
        
        
    def _calc_HCT(self, abs_cyan, abs_IR, slope, intercept):
        '''Function to calculate the HCT value using absorbance at Cyan
        and absorbance at IR and the optical calibration values
            
        :param float absorbanceCyan
            
        :param float absorbanceIR
            
        :return: float HCT calibrated
        '''
        # Steps 56 - 57
        intercept = float(intercept)
        slope = float(slope)
            
        HCT_measured = abs_cyan - abs_IR
        HCT_calibrated = (HCT_measured - intercept)/slope
        return HCT_calibrated
    
        
    def test_INR_meas_calculation(self):
        '''This tests assesses the HCT measurement functionality
        
            The test will take 3 dry OHCT measurements
            Move the servo driver to filter position 4
            and take 3 wet OHCT measurements.
            Then it will calculate the HCT%.
            The test will verify that the HCT measured
            by the instrument matches the HCT calculated
            by the test.

        '''

        self.logging.info('*** Test Start: HCT measurement Test')
        
        excitation_time = 200 # LED intensity for optical measurement
        HCT_calc_status = False
        
        set_OHCT_position(1)
        
        # Step 4 / step 32
        self.move_spectrometer_head()
        
        # Steps 5 - 10 / steps 33 - 38
        for index in range(3):
            self.wait_for_serial_output(
                XMSG_COMMAND_COMPLETE,
                test_step = False,
                wrapped_command = application.move_optics_head(index))
            
            self.sleep(3)
            
            self.wait_for_serial_output(
                XMSG_COMMAND_COMPLETE,
                test_step = False,
                wrapped_command = application.read_photodiode(index, excitation_time, index))

            self.sleep(3)
        
        # Step 11 / step 39
        self.move_spectrometer_head()
        
        # Step 12 / step 40
        set_OHCT_position(HCT_OUT_OF_RANGE_FILTER)
        
        # Steps 13 - 18 / steps 41 - 46
        for index in range(3):
            self.wait_for_serial_output(
                XMSG_COMMAND_COMPLETE,
                test_step = False,
                wrapped_command = application.move_optics_head(index))
            
            self.sleep(3)
            
            self.wait_for_serial_output(
                XMSG_COMMAND_COMPLETE,
                test_step = False,
                wrapped_command = application.read_photodiode(index, excitation_time, index + 3))
            
            self.sleep(3)
        
        # Step 19 / step 47
        serOut = self.wait_for_serial_output(
                wait_for,
                test_step = False,
                wrapped_command = application.calculate_hct_from_data())

        voltage_measured = []
        
        if not serOut:
            self.logging.info("ERROR: Failed to calculate HCT value!")
        else:
            serLines = serOut.replace("\r", "").split("\n")
            for line in serLines:
                if 'HCT Value' in line:
                    line = line.split("=")[1].strip()
                    HCT_value_uut = re.search(r'\d+.\d*', line).group()
                elif 'VOLTS' in line:
                    line = line.split("|")[1].strip()
                    voltageValue = re.search(r'-?\d+.\d*', line).group()
                    self.logging.info(voltageValue)
                    voltage_measured.append(float(voltageValue))
        
        serOut = self.wait_for_serial_output( MEAS_STATE_IDLE )
        
        # Step 20
        serOut = self.wait_for_serial_output(
                MEAS_STATE_IDLE,
                test_step = False,
                wrapped_command = self.application.dev_print_optical_values())
        
        if not serOut:
            self.logging.info("ERROR: Failed to print optical calibration values!")
        else:
            serLines = serOut.replace("\r", "").split("\n")
            for line in serLines:
                if (OPTICAL_HCT_SLOPE and OPTICAL_HCT_INTERCEPT) in line:
                    slope_line = line.split(OPTICAL_HCT_SLOPE)[1].strip()
                    intercept_line = line.split(OPTICAL_HCT_INTERCEPT)[1].strip()
                    optical_cal_slope = re.search(r'\d+.\d*', slope_line).group()
                    optical_cal_intercept = re.search(r'\d+.\d*', intercept_line).group()    
        
        # Absorbance at Cyan and at IR wavelength
        absorbance_cyan, absorbance_IR = self._calc_absorbance(voltage_measured)
        
        # HCT measured calculated - absorbance at cyan - absorbance at IR
        # and then calibration coefficients are added to get calibrated HCT value
        HCT_value_icr = self._calc_HCT(absorbance_cyan, absorbance_IR, optical_cal_slope, optical_cal_intercept)
        
        # Check if the calculations by the instrument match manual calculations
        HCT_difference = abs(float(HCT_value_icr) - float(HCT_value_uut))
        if HCT_difference <= tolerance:
            HCT_calc_status = True
        
        # Initialise spectrometer and filter back to home position
        set_OHCT_position(PLASMA_FILTER)   
        self.move_spectrometer_head()
        
        self.logging.info('HCT value from UUT: {}'.format(HCT_value_uut))
        self.logging.info('HCT value from ICR: {}'.format(HCT_value_icr))
        self.logging.info('Difference in calculations: {}'.format(HCT_difference))
        
        assert HCT_calc_status, 'ERROR: HCT value from calculations and instrument do not match'
