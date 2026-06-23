'''
Created on 6th of June

Verifying QOS command averaging calculations.

Extracting wet and dry spectrometer data.
Storing them in .csv file and extracting the values.

Averaging the data over the start wavelength and end wavelength for each
spatial scan point between start position and end position.
For selected channel and for pre scan data, average the data over 
start wavelength

@author: TP
'''

from __future__ import absolute_import
import numpy as np
import re

from framework.test.test import BaseTestCase
from framework.application import application
from framework.immuno import immuno_constants

from framework.assay_general.constants import PLASMA, SPECTRO_COMMAND_COMPLETE
from framework.immuno.immuno_constants import (OPERATION_AVG_WITH_PEAK, OPERATION_AVG_WITH_SUBTRACTION,
                                               OPERATION_AVG_WITH_DIVISION, OPERATION_SUM_WITH_SUBTRACTION
                                               )



SPDG_CSV_WET = immuno_constants.SPDG_CSV_PATH_FILE_NAME_WET
SPDG_CSV_DRY = immuno_constants.SPDG_CSV_PATH_FILE_NAME_DRY

QOS_optical_signal_tol = 0.5
TOLERANCE = 0.1


class TestQOSCalculations(BaseTestCase):

    
    def compare_calculated_calibrated_value(self, cal_curve_params, value_in_uut, value_out_uut, assay_nr):
        ''' Assay LUT for the effect of HCT on D-Dimer values is extracted
            from the auditlog file and applied to D-Dimer values.
        '''
        
        calibrated_values_match = False
        
        conv_factor = cal_curve_params[0]
        cal_curve = cal_curve_params[1]
        
        x_values = []
        y_values = []
        
        for lst in cal_curve:
            x_values.append(lst[0])
            y_values.append(lst[1])
            
        if conv_factor != 0.0:
            for i in range(len(x_values)-1):
                x_start = x_values[i]
                x_end = x_values[i+1]
                y_int_start = y_values[i]
                y_int_end = y_values[i+1]
                
                if ((x_start <= value_in_uut < x_end) and ((x_end - x_start) != 0)):
                    y_start = y_int_start/conv_factor
                    y_end = y_int_end/conv_factor
                    
                    slope = (y_end - y_start)/(x_end - x_start)
                    intercept = y_start
                    
                    calibrated_value = slope*(value_in_uut - x_start) + intercept
            
                    self.logging.info('Calibrated value from test: {} and from UUT: {} for assay {}'
                                      .format(calibrated_value, value_out_uut, assay_nr))
                    
                    if (abs(calibrated_value - value_out_uut) < TOLERANCE):
                        calibrated_values_match = True
        else:
            self.logging.error('ERROR: Can Not Divide by zero')
        
        return calibrated_values_match
    

    def calculate_calibrated_value(self, cal_curve_params, value_in_uut, assay_nr):
        ''' Assay LUT values for the appropriate assay is extracted
            from the auditlog file and applied to assay values.
        '''
        
        conv_factor = cal_curve_params[0]
        cal_curve = cal_curve_params[1]
        
        x_values = []
        y_values = []
        
        for lst in cal_curve:
            x_values.append(lst[0])
            y_values.append(lst[1])
            
        if conv_factor != 0.0:
            for i in range(len(x_values)-1):
                x_start = x_values[i]
                x_end = x_values[i+1]
                y_int_start = y_values[i]
                y_int_end = y_values[i+1]
                
                if ((x_start <= value_in_uut < x_end) and ((x_end - x_start) != 0)):
                    y_start = y_int_start/conv_factor
                    y_end = y_int_end/conv_factor
                    
                    slope = (y_end - y_start)/(x_end - x_start)
                    intercept = y_start
                    
                    calibrated_value = slope*(value_in_uut - x_start) + intercept
                    
                    self.logging.info('Calibrated value from test: {} for assay {}'
                                      .format(calibrated_value, assay_nr))
        else:
            self.logging.error('ERROR: Can Not Divide by zero')
        
        return calibrated_value
        
    
    def calculate_comp_factor(self, compensation_params, HCT_value, sample_type):
        ''' Compensation factor depends on the sample
            If the sample is plasma the compensation factor is 1
            If the sample is blood the compensation factor depends on the HCT% value
        '''
        
        threshold_1 = compensation_params[0]
        threshold_2 = compensation_params[1]
        slope_low = compensation_params[2]
        slope_mid = compensation_params[3]
        slope_high = compensation_params[4]

        mid_point = (threshold_1 + threshold_2)/2
        uncorrected_result = 1.0
        
        if sample_type == PLASMA:
            comp_factor = 1
        else:
            # LOW ZONE
            if HCT_value < threshold_1:
                mid_zone_offset = (mid_point - threshold_1)*slope_mid
                zone_specific = (threshold_1 - HCT_value)*slope_low

            # HIGH ZONE
            elif threshold_2 < HCT_value:
                mid_zone_offset = (mid_point - threshold_2)*slope_mid
                zone_specific = (threshold_2 - HCT_value)*slope_high

            #] MID ZONE
            else:
                mid_zone_offset = 0.0
                zone_specific = (mid_point - HCT_value)*slope_mid

            comp_factor = uncorrected_result + mid_zone_offset + zone_specific

        return comp_factor
    
        
    def calculate_compensated_value(self, compensated_results, comp_factor_test):
        
        compensated_values_match = False
        
        COMP_FACTOR_TOL = TOLERANCE/10
        FINAL_RESULT_TOL = TOLERANCE*1000
        
        comp_factor_uut = compensated_results[0]
        uncompensated_val_uut = compensated_results[1]
        compensated_val_uut = compensated_results[2]
        
        comp_factor_diff = abs(comp_factor_uut - comp_factor_test)
        
        if (comp_factor_diff < COMP_FACTOR_TOL):
            compensated_val = uncompensated_val_uut * comp_factor_uut
            
            self.logging.info('Compensation factor from test: {} and from UUT: {}'
                              .format(comp_factor_test, comp_factor_uut))
            self.logging.info('Compensated value from test: {} and from UUT: {}\n'
                              .format(compensated_val, compensated_val_uut))
            
            if (abs(compensated_val - compensated_val_uut) < FINAL_RESULT_TOL):
                compensated_values_match = True
        else:
            self.logging.info('Compensation factor from test: {} and from UUT: {}'
                              .format(comp_factor_test, comp_factor_uut))
            self.logging.error('Compensation Factor calculated does not match factor applied by UUT.')
            return compensated_values_match
            
        return compensated_values_match
        
    
    def get_SPDG_QOS(self, channel, wet_or_dry):
        
        status = False

        #INS SPDG 5 [channel] [wet/dry]
        data_type = 5 # data type 5 Spatial

        wait_for = SPECTRO_COMMAND_COMPLETE
        look_for_re = r'pixelData:\s*\[(.*)\]'
        spdg_data = []
        
        command = application.get_scan_data(data_type, channel, wet_or_dry) 
        
        raw_spectra_data = self.wait_for_serial_output(wait_for, timeout=50,
            test_step=False, wrapped_command=command, verbose=False)
        
        raw_spectra_data = str(raw_spectra_data)
        
        split_data = raw_spectra_data.split('\n')
        
        for _i, pixels in enumerate(split_data):
            match=re.search(look_for_re, pixels)
            if match:
                pixels = match.group(1).split(', ')
                spdg_data.append(pixels)
                status = True
        return status, spdg_data
    
    
    @staticmethod  
    def transpose_SPDG_QOS(spectra_data, spdg_file_name):
        
        with open(spdg_file_name, 'w') as outfile:
            
            for _, item in enumerate(spectra_data):
                outfile.write(','.join(item))
                outfile.write('\r\n')
                

    def apply_narrow_limits(self, start_pos, stop_pos, left_edge, right_edge, step_size, num_of_spectra_per_pos):
        ''' Narrowing the range of scans performed by the spectrometer'''
        
        number_of_steps = (right_edge - left_edge) // step_size
        
        if (start_pos == left_edge) and (stop_pos == right_edge):
            new_start_idx = 0
            new_stop_idx = number_of_steps * num_of_spectra_per_pos
            
        elif (left_edge > start_pos) or (right_edge < stop_pos):
            self.logging.error('ERROR_QOS_INVALID_START_STOP_RANGE')
            
        else:
            new_start_idx = ((start_pos - left_edge) // step_size) * num_of_spectra_per_pos
            new_stop_idx = ((stop_pos - left_edge) // step_size) * num_of_spectra_per_pos
            
            self.logging.info('QOS range was narrowed down to {} - {}'.format(new_start_idx, new_stop_idx))
        
        return new_start_idx, new_stop_idx
    
    
    def apply_narrow_waveband(self, window_size, wavelength_min, wavelength_max, start_of_band, end_of_band):
        ''' Narrowing the range of wavelengths scanned by the spectrometer'''
        
        num_wavelengths = (end_of_band - start_of_band) // 2 + 1
        total_num_wavelengths = (wavelength_max - wavelength_min) // 2 + 1
        
        difference_in_pixels = window_size - total_num_wavelengths
        
        pixel_window = num_wavelengths + difference_in_pixels
            
        narrow_waveband_start = (start_of_band - wavelength_min) // 2
        narrow_waveband_end = narrow_waveband_start + pixel_window
        
        self.logging.info('Waveband range index narrowed from {} - {} to {} - {}'
                          .format(wavelength_min, wavelength_max, narrow_waveband_start, narrow_waveband_end))
            
        return narrow_waveband_start, narrow_waveband_end
          
        
    @staticmethod
    def extract_data_for_QOS_calculations(
            spectro_data, new_start_idx, new_stop_idx, narrow_waveband_start, narrow_waveband_end):

        spectro_data = np.asarray(spectro_data).astype(float)
             
        useful_data = spectro_data[(new_start_idx):(new_stop_idx), (narrow_waveband_start):(narrow_waveband_end)]
        
        return useful_data
    
    
    def extract_data_for_QOSNP_calculations(self, spectro_data):

        useful_data = np.asarray(spectro_data).astype(float)

        return useful_data
    
    
    def return_integration_time_idx(self, int_time_0, int_time_1, int_time_2, new_int_time):
        
        if new_int_time == int_time_0:
            new_int_time_idx = 0
        elif new_int_time == int_time_1:
            new_int_time_idx = 1
        elif new_int_time == int_time_2:
            new_int_time_idx = 2
        else:
            self.logging.error('ERROR_INVALID_INTEGRATION_TIME')
            
        return new_int_time_idx
    
         
    def find_optical_signal_peak(
            self, spectro_data_dry, spectro_data_wet, start_wavelength, num_of_spectra_per_pos,
            new_int_time_idx, num_of_pixels, wavelengths, nominal_wavelength, tolerance=5):
          
        max_peak_value = 0.0
        min_wavelength_diff_idx = 0
        step_size = 2
        method='peak wavelength used'
          
        num_of_wavelengths = len(spectro_data_wet[0])
        end_wavelength = start_wavelength + (num_of_wavelengths)*step_size
        self.logging.info(end_wavelength)
          
        for idx in range (0, len(spectro_data_wet), num_of_spectra_per_pos):
            pixel_data_arr = spectro_data_wet[idx + new_int_time_idx]
            pixel_data = np.array(pixel_data_arr).tolist()
            peak_value = max(pixel_data)
            peak_wave_idx = pixel_data.index(peak_value)
            if peak_value > max_peak_value:
                max_peak_value = peak_value
                max_wave_idx = peak_wave_idx
                max_scan_idx = idx + new_int_time_idx
                max_pixel_data = pixel_data

        peak_wavelength_calculated = wavelengths[max_wave_idx]
        peak_wavelength_used = peak_wavelength_calculated
  
        if (nominal_wavelength - tolerance > peak_wavelength_calculated) or (nominal_wavelength + tolerance < peak_wavelength_calculated):
            self.logging.info("Outside tolerance using nominal wavelength instead")

            method='nominal wavelength used'
            
            peak_wavelength_used = nominal_wavelength
            prev_wavelength_diff = abs(wavelengths[0] - peak_wavelength_used)

            nominal_wavelength_idx = 0
            for wavelength in wavelengths:
                wavelength_diff = abs(wavelength - peak_wavelength_used)
                
                if wavelength_diff < prev_wavelength_diff:
                    min_wavelength_diff_idx = nominal_wavelength_idx

                prev_wavelength_diff = wavelength_diff
                nominal_wavelength_idx += 1

            max_wave_idx = min_wavelength_diff_idx
            
            max_peak_value = 0.0
             
            for idx in range (0, len(spectro_data_wet), num_of_spectra_per_pos):
                pixel_data_arr = spectro_data_wet[idx + new_int_time_idx]
                pixel_data = np.array(pixel_data_arr).tolist()
                peak_value = pixel_data[max_wave_idx]

                if peak_value > max_peak_value:
                    max_peak_value = peak_value
                    max_scan_idx = idx + new_int_time_idx
                    max_pixel_data = pixel_data
        
        self.logging.info("MAX WAVE IDX: {}".format(max_wave_idx))
        self.logging.info("MAX SCAN IDX: {}".format(max_scan_idx))
        self.logging.info("MAX PIXEL DATA: {}".format(max_pixel_data))
        self.logging.info("PEAK VALUE: {}".format(max_peak_value))
        self.logging.info("PEAK WAVELENGTH: {}".format(wavelengths[max_wave_idx]))

        num_pixels = len(max_pixel_data[max_wave_idx-num_of_pixels:max_wave_idx+num_of_pixels+1])
        
        peak_average_dry = sum(spectro_data_dry[max_scan_idx][max_wave_idx-num_of_pixels:max_wave_idx+num_of_pixels+1])/num_pixels
        peak_average_wet = sum(spectro_data_wet[max_scan_idx][max_wave_idx-num_of_pixels:max_wave_idx+num_of_pixels+1])/num_pixels
          
        return peak_wavelength_used, peak_wavelength_calculated, peak_average_dry, peak_average_wet, method
     
    
    def get_QOSNP_value(self, dry_peak_value, wet_peak_value, new_int_time, highest_int_time, offset):
                    
        dry_peak_value *= (highest_int_time/new_int_time)
        self.logging.info('highest_int_time=:{}'.format(highest_int_time))  
        self.logging.info('new_int_time=:{}'.format(new_int_time))      
        self.logging.info('dry_peak_value=:{}'.format(dry_peak_value)) 

        wet_peak_value *= (highest_int_time/new_int_time)
        self.logging.info('wet_peak_value=:{}'.format(wet_peak_value)) 

        QOSNP_value = wet_peak_value - dry_peak_value + offset
        
        return dry_peak_value, wet_peak_value, QOSNP_value
        
        
    def compare_QOSNP_calc_results(
            self, dry_test, wet_test, dry_uut, wet_uut, QOSNP_value_test, QOSNP_value_uut):
        
        self.logging.info('Wet result from test: {} and from uut {}'.format(wet_test, wet_uut))
        self.logging.info('Dry result from test: {} and from uut {}'.format(dry_test, dry_uut))
        
        self.logging.info('QOSNP optical signal from test: {} and from uut {}'.format(QOSNP_value_test, QOSNP_value_uut))
        
        return (abs(QOSNP_value_test - QOSNP_value_uut) < QOS_optical_signal_tol)
        
    @staticmethod
    def normalise_optical_signal(signal, new_int_time, highest_int_time):
        ''' Normalising the signal value for the integration time.
            Note: integration times are set in the SSCPARAM command.
        '''
        signal *= (highest_int_time / new_int_time)
        
        return signal
    
    
    def optical_signal_analysis(self, spectro_data, num_of_spectra_per_pos, new_int_time_idx):
        ''' Calculate the average of the wavelengths for each scanning position (index)'''
        
        avg_list = []
            
        for idx in range(0, len(spectro_data), num_of_spectra_per_pos):
            sum_wavelength = 0.0
            for pixel in range(len(spectro_data[idx])):
                pixel_data = spectro_data[idx + new_int_time_idx][pixel]
                sum_wavelength += float(pixel_data)
            avg_wavelength = sum_wavelength/len(spectro_data[idx])
            avg_list.append(avg_wavelength)

        return avg_list
    
    
    def get_dry_and_wet_peak_values(
            self, dry_avg_peak, wet_avg_peak, new_int_time, highest_int_time, num_of_spectra_per_pos):
        ''' Finding the maximum average over all scanning positions
            and normalising the average value for integration times.
            This is to find the optical signal when peak method is
            selected when using the QOS command.
            Note: integration times are set in the SSCPARAM command.
        '''
        
        wet_avg_peak_value = max(wet_avg_peak)
        peak_index = wet_avg_peak.index(wet_avg_peak_value)
        peak_index_rel_all = peak_index*num_of_spectra_per_pos + 1
        
        self.logging.info('WET Peak Index: {}'.format(peak_index_rel_all))
        
        dry_avg_peak_value = dry_avg_peak[peak_index]
        
        dry_avg_peak_value *= (highest_int_time/new_int_time)
        wet_avg_peak_value *= (highest_int_time/new_int_time)
        
        return dry_avg_peak_value, wet_avg_peak_value
    
        
    def get_QOS_value(self, operation, dry_avg, wet_avg, dry_scan_not_used):
        ''' Methods 0 (OPERATION_AVG_WITH_PEAK), 1 (OPERATION_AVG_WITH_SUBTRACTION) and 6 (OPERATION_SUM_WITH_SUBTRACTION)
        when using the QOS command perform subtraction of the wet value and the dry value where as method 2
        (OPERATION_AVG_WITH_DIVISION) uses division
        '''

        if operation in [OPERATION_AVG_WITH_PEAK, OPERATION_AVG_WITH_SUBTRACTION, OPERATION_SUM_WITH_SUBTRACTION]:
            if dry_scan_not_used:
                QOS_value = wet_avg
            else:
                QOS_value = wet_avg - dry_avg
        
        elif operation == OPERATION_AVG_WITH_DIVISION and not dry_scan_not_used:
            QOS_value = wet_avg / dry_avg
        
        else:
            self.logging.info('ERROR_QOS_INVALID_METHOD')
            
        return QOS_value
    
    
    def compare_QOS_calc_results(self, wet_test, wet_uut, dry_test, dry_uut, QOS_value, QOS_value_uut):
        self.logging.info('Wet result from test: {} and from uut {}'.format(wet_test, wet_uut))
        self.logging.info('Dry result from test: {} and from uut {}'.format(dry_test, dry_uut))
        
        self.logging.info('QOS optical signal from test: {} and from uut {}'.format(QOS_value, QOS_value_uut))
        
        return (abs(QOS_value - QOS_value_uut) < QOS_optical_signal_tol)
    
    
    def get_spectra_data_from_buffer(self, channel=0, spdg_csv_file_dry=SPDG_CSV_DRY, spdg_csv_file_wet=SPDG_CSV_WET):
        #1-a) Dry Spectra readings from buffer into an array.
        try:
            spectra_read_dry, spdg_data_dry = self.get_SPDG_QOS(channel, wet_or_dry = 0)
             
            assert spectra_read_dry
             
        except AssertionError:
            self.logging.info('Getting dry spectra readings from buffer - FAIL')
            
        #1-b) Wet Spectra readings from buffer into an array.
        try:
            spectra_read_wet, spdg_data_wet = self.get_SPDG_QOS(channel, wet_or_dry = 1)
             
            assert spectra_read_wet
             
        except AssertionError:
            self.logging.info('Getting wet spectra readings from buffer - FAIL')
        
        # 1-c) Extract spdg.pkl content and create spdg_dry.csv that can be used for calculations

        self.transpose_SPDG_QOS(spdg_data_dry, spdg_csv_file_dry)

        # 1-d) Extract spdg.pkl content and create spdg_wet.csv that can be used for calculations

        self.transpose_SPDG_QOS(spdg_data_wet, spdg_csv_file_wet)
        
        return spdg_data_dry, spdg_data_wet


    def get_spectro_data_for_QOS_calculations(self, start_position, stop_position,
                                              left_edge, right_edge,
                                              step_size, channel, num_of_spectra_per_pos, window_size,
                                              wavelength_min, wavelength_max,
                                              start_of_band, end_of_band):
        
        # Get spectra data from buffer and return an array of the spectra data.
        spdg_data_dry, spdg_data_wet = self.get_spectra_data_from_buffer(channel)
        
        new_start_pos, new_stop_pos = self.apply_narrow_limits(
            start_position, stop_position, left_edge, right_edge, step_size, num_of_spectra_per_pos)
        
        new_start_wavelength, new_stop_wavelength = self.apply_narrow_waveband(
            window_size, wavelength_min, wavelength_max, start_of_band, end_of_band)
        
        spdg_data_dry_for_QOS = self.extract_data_for_QOS_calculations(
            spdg_data_dry, new_start_pos, new_stop_pos, new_start_wavelength, new_stop_wavelength)
        
        spdg_data_wet_for_QOS = self.extract_data_for_QOS_calculations(
            spdg_data_wet, new_start_pos, new_stop_pos, new_start_wavelength, new_stop_wavelength)
        
        return spdg_data_dry_for_QOS, spdg_data_wet_for_QOS
            
    def sort_and_truncate_sides(self, unsorted_averages, truncate_low, truncate_high):
        sorted_averages = sorted(unsorted_averages)
        if truncate_high:
            return sorted_averages[truncate_low:-truncate_high]
        else:
            return sorted_averages[truncate_low:]

    def truncate_averages(self, wet_averages, dry_averages, truncate_low, truncate_high, operation, dry_scan_not_used, algorithm="order_by_diff"):
        """
            This calculates the truncation of the averages lists. There was some uncertainty on the correct algorithm
            based on requirements and design documents, but Brian McGuigan suggests that using the difference ("order_by_diff")
            is the correct method (except for when ignoreDryScan is set, when "order_by_wet" is correct)

            It is suspected that most operation modes in V5 in time of writing have implemented separate ordering,
            so that is algorithm "truncate_separately" here.

            The default is set to the correct algorithm.
        """
        self.logging.info("wet list: {} \ndry list{} \ntruncate low: {}\ntruncate high: {}".format(wet_averages, dry_averages, truncate_low, truncate_high))

        if dry_scan_not_used or algorithm == "order_by_wet":
            # pair the values of the 2 lists by index then sort by the wet values
            paired_averages = list(zip(wet_averages, dry_averages))
            truncated_averages = self.sort_and_truncate_sides(paired_averages, truncate_low, truncate_high)
            # re-populate individual lists
            wet_truncated, dry_truncated = list(zip(*truncated_averages))
        elif algorithm == "order_by_diff":
            # calculate "diff" (depending on operation, this is wet-dry or wet/dry)
            # then sort by diff to decide which pairs of wet/dry to truncate
            paired_averages = list(zip(wet_averages, dry_averages))
            if operation == OPERATION_AVG_WITH_DIVISION:
                diff = [w / d for w, d in paired_averages]
            else:
                diff = [w - d for w, d in paired_averages]
            triplet_averages = list(zip(diff, wet_averages, dry_averages))
            truncated_averages = self.sort_and_truncate_sides(triplet_averages, truncate_low, truncate_high)
            # re-populate individual lists
            _, wet_truncated, dry_truncated = list(zip(*truncated_averages))
        else:
            # Algorithm: truncate_separately
            wet_truncated = self.sort_and_truncate_sides(wet_averages, truncate_low, truncate_high)
            dry_truncated = self.sort_and_truncate_sides(dry_averages, truncate_low, truncate_high)

        return wet_truncated, dry_truncated


    def verify_QOS_calculations(self, spdg_data_dry_for_QOS, spdg_data_wet_for_QOS, num_of_spectra_per_pos, operation, 
                                wet_uut, dry_uut, new_int_time, int_time_0, int_time_1, int_time_2, QOS_value_uut,
                                dry_scan_not_used=0, truncate_low=0, truncate_high=0):
        int_time_idx = self.return_integration_time_idx(
            int_time_0, int_time_1, int_time_2, new_int_time)

        wet_averages = self.optical_signal_analysis(
            spdg_data_wet_for_QOS, num_of_spectra_per_pos, int_time_idx)

        dry_averages = self.optical_signal_analysis(
            spdg_data_dry_for_QOS, num_of_spectra_per_pos, int_time_idx)

        if truncate_low or truncate_high:
            wet_averages, dry_averages = self.truncate_averages(wet_averages, dry_averages,
                                                                truncate_low, truncate_high,
                                                                operation, dry_scan_not_used)

        if operation == OPERATION_AVG_WITH_PEAK:
            dry_optical_signal, wet_optical_signal = \
                self.get_dry_and_wet_peak_values(dry_averages, wet_averages, new_int_time,
                                                 int_time_0, num_of_spectra_per_pos)

        else:
            if operation == OPERATION_SUM_WITH_SUBTRACTION:
                wet_optical_signal = sum(wet_averages)
                dry_optical_signal = sum(dry_averages)
            else:
                # get the overall average
                wet_optical_signal = np.average(wet_averages)
                dry_optical_signal = np.average(dry_averages)

            # Performing normalizing on WET spectrometer data
            wet_optical_signal = self.normalise_optical_signal(wet_optical_signal, new_int_time, int_time_0)

            # Performing normalizing on DRY spectrometer data
            dry_optical_signal = self.normalise_optical_signal(dry_optical_signal, new_int_time, int_time_0)


        QOS_value = self.get_QOS_value(operation, dry_optical_signal, wet_optical_signal, dry_scan_not_used)
        
        
        return self.compare_QOS_calc_results(wet_optical_signal, wet_uut, dry_optical_signal, dry_uut, QOS_value, QOS_value_uut)
    
    
    def find_peak_and_set_wave_max_and_min(self, channel, num_of_spectra_per_pos, new_int_time,
                                           int_time_0, int_time_1, int_time_2, start_wavelength): 

        # Get spectra data from buffer and return an array of the spectra data.
        
        _,spdg_data_wet = self.get_spectra_data_from_buffer(channel)
        
        spectro_data_wet = self.extract_data_for_QOSNP_calculations(spdg_data_wet)
        
        int_time_idx = self.return_integration_time_idx(
            int_time_0, int_time_1, int_time_2, new_int_time)
        
        max_peak_value = 0.0
        step_size = 2

        num_of_wavelengths = len(spectro_data_wet[0])
        end_wavelength = start_wavelength + (num_of_wavelengths)*step_size
          
        list_of_wavelengths = [i for i in range(start_wavelength, end_wavelength, step_size)]
        self.logging.info('****************************list of wavelength is:{}'.format(list_of_wavelengths))
          
        for idx in range (0, len(spectro_data_wet), num_of_spectra_per_pos):
            pixel_data_arr = spectro_data_wet[idx + int_time_idx]
            pixel_data = np.array(pixel_data_arr).tolist()
            peak_value = max(pixel_data)
            peak_wave_idx = pixel_data.index(peak_value)
            if peak_value > max_peak_value:
                max_peak_value = peak_value
                max_wave_idx = peak_wave_idx

        peak_wavelength_calculated = list_of_wavelengths[max_wave_idx]
        
        WAVELENGTH_MIN = int(peak_wavelength_calculated/10)*10-20
        WAVELENGTH_MAX = int(peak_wavelength_calculated/10)*10+20
    
        if ((int(peak_wavelength_calculated)%2)==0):
            NOMINAL_WAVELENGTH = int(peak_wavelength_calculated)
             
        else:
            NOMINAL_WAVELENGTH = int(peak_wavelength_calculated)+1
        
        return WAVELENGTH_MIN, WAVELENGTH_MAX, NOMINAL_WAVELENGTH
    
    
    def verify_QOSNP_calculations(self, channel, num_of_spectra_per_pos, new_int_time, int_time_0, int_time_1, int_time_2,
                                  start_wavelength, num_of_pixels, wavelengths, nominal_wavelength, offset=0, tolerance=5):
        
        # Get spectra data from buffer and return an array of the spectra data.
        spdg_data_dry, spdg_data_wet = self.get_spectra_data_from_buffer(channel)
        
        spdg_data_dry_for_QOSNP = self.extract_data_for_QOSNP_calculations(spdg_data_dry)
        
        spdg_data_wet_for_QOSNP = self.extract_data_for_QOSNP_calculations(spdg_data_wet)
        
        int_time_idx = self.return_integration_time_idx(
            int_time_0, int_time_1, int_time_2, new_int_time)
        
        peak_wavelength_used, peak_wavelength_calculated, peak_average_dry, peak_average_wet, method = self.find_optical_signal_peak(
            spdg_data_dry_for_QOSNP, spdg_data_wet_for_QOSNP, start_wavelength, num_of_spectra_per_pos, int_time_idx, num_of_pixels,
            wavelengths, nominal_wavelength, tolerance)
        
        dry_peak_value, wet_peak_value, QOSNP_value = self.get_QOSNP_value(
            peak_average_dry, peak_average_wet, new_int_time, int_time_0, offset)
        
        return peak_wavelength_used, peak_wavelength_calculated, dry_peak_value, wet_peak_value, QOSNP_value, method
