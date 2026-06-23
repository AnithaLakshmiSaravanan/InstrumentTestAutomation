
'''
Created on 03 Jan 2019

@author: jgf,rh,lm, tp

@brief test_alt_inr_happypath
@details
Alternate INR test happy path, based on test_inr_happypath.py

Outline Change Requirements:
R1. Add changes to satsify rig detected changes caused by 6 sigma POCI changes
R2. After the UUT has displayed the calculated value and units, test Alternate INR Results
R3. Validate Comment facility as before
'''

from __future__ import absolute_import
import numpy as np
import math
import re

from framework.inr.inr_results import inr_results
from framework.inr.inr_results import linear_regression
from framework.inr.inr_results import compensation_params
from framework.assay_general.Audit_Log_Mes_File import AuditLogFile


from framework.assay_general.constants import FINGER_STICK_BLOOD, PLASMA, SPECTRO_BIN_MEAN
from framework.assay_general.constants import AUDITLOG, MES_TYPE, LISTING_AUDITLOG, FILE_STATUS_OK_INDICATOR
from framework.inr.inr_constants import CLOT_TIMEOUT, TOLERANCE
from framework.inr.base_test_inr import BaseTestInr


# This is because python3 rounds halves to nearest even number 
def special_round(x, d=0):
    p = 10 ** d
    if x > 0:
        return float(np.floor((x * p) + 0.5))/p
    else:
        return float(np.ceil((x * p) - 0.5))/p

class BaseTestCalculations(BaseTestInr):

    def setup(self):
        super(BaseTestCalculations, self).setup()
        self.logging.debug("BaseTestCalculations.setup()")
        self.UUT = inr_results('UUT')
        self.ICR = inr_results('ICR')
        self.comp_params = compensation_params
        self.linear_regression = linear_regression


    '''
    @function get_highest_MES_file_name
    @param[in] self
    @return newest MES file created by the instrument
    '''

    def get_highest_MES_file_name(self):
        command = 'FILE DIR %s' % (AUDITLOG)
        #self.logging.info('sending command = %s' % (command))
        auditlog_list = self.wait_for_serial_output(FILE_STATUS_OK_INDICATOR,
                                                 timeout=60,
                                                 test_step=True,
                                                 error_condition='ERROR_FILE_OPEN_FAIL',
                                                 wrapped_command=command)
        ''' process the returned console output '''
        if not auditlog_list:
            self.logging.error("ERROR: Failed to list auditlog files!")
        else:
            auditlog_list = auditlog_list.replace("\r", "").split("\n")
            first=None # inclusive
            last=None  # non-inclusive

            for lineNo, line in enumerate(auditlog_list):
                if line.startswith(LISTING_AUDITLOG) and (first is None):
                    first = lineNo

                if (FILE_STATUS_OK_INDICATOR in line) and (first is not None):
                    last = lineNo

            if (first is not None) and (last is not None):
                auditlog_list = auditlog_list[first:last]

        value = 0
        data = iter(auditlog_list)
        try:
            while True:
                line = next(data)
                if MES_TYPE in line:
                    line = line.split('B)')[1].strip()
                    num = re.search(r'\d+', line).group()
                    num = int(num)
                    if num > value:
                        value = num
        except StopIteration:
            #End of the data
            pass

        return value


    '''
    @function extract_data_for_INR_calculations
    @param[in] class_icr - output from .MES file
    @param[in] spectro_data - list of lists of spectral data
    @return useful_data - [:; ((centre_wavelengt - half_bin_width):(centre_wavelength + half_bin_width))]
    '''

    def _extract_data_for_INR_calculations(self, class_icr, spectro_data):
        spectro_data = np.asarray(spectro_data).astype(float)

        centre_wavelength = class_icr.centre_wavelength_index
        bin_width = class_icr.half_bin_width
        start = centre_wavelength - bin_width
        end = centre_wavelength + bin_width

        useful_data= spectro_data[:, (start):(end + 1)]
        useful_data = np.transpose(useful_data)

        return useful_data


    '''
    @function calculate_spectral_data_average
    @param[in] method SPECTRO_BIN_MEAN
    @param[in] spectroData - list of lists of spectral data
    @return spectr_data_average - the spectral data average
    '''


    def _calculate_spectral_data_average(self, method, useful_data):
        # Chosen bin method-defined in the MES file
        # Calculate the average of pixel values at each time
        if method == SPECTRO_BIN_MEAN:
            spectro_data_average = np.mean(useful_data, axis=0) #average over several pixels

        return spectro_data_average


    '''
    @function calculate_moving_pixel_average
    @param[in] class_icr - output from .MES file
    @param[in] scan_index - scan number
    @param[in] spectro_data_average calculated average around the pixel of interest
    @return pixel moving average
    '''

    def _calculate_moving_pixel_average(self, class_icr, scan_index, spectro_data_average):
        # Calculate the moving average of pixel values over time (0.5s)
        pixel_amplitude_accumulator = 0
        moving_average_length = class_icr.moving_average_length
        number_points = moving_average_length

        # If not enough scans, average over available data
        if scan_index < moving_average_length:
            number_points = scan_index + 1

        # Calculate average starting from scan number and working backwards
        index = scan_index
        for _ in range(number_points):
            pixel_amplitude_accumulator += spectro_data_average[index]
            index -= 1

        pixel_average = pixel_amplitude_accumulator/number_points

        return pixel_average


    '''
    @function calculate_amplitude_change
    @param[in] class_icr - output from .MES file
    @param[in] scan_index - scan number
    @param[in] spectro_data_average - calculated average around the pixel of interest
    @return drop - difference between two consecutive moving average amplitudes
    '''

    def _calculate_amplitude_change(self, class_icr, scan_index, spectro_data_average):
        # Calculate the change in the average pixel amplitude between two consecutive scans
        if scan_index == 0:
            class_icr.moving_average_amplitude_previous = spectro_data_average[0]
            class_icr.moving_average_amplitude = spectro_data_average[0]
        else:
            class_icr.moving_average_amplitude_previous = class_icr.moving_average_amplitude
            class_icr.moving_average_amplitude = self._calculate_moving_pixel_average(class_icr, scan_index, spectro_data_average)

        amplitude_change = class_icr.moving_average_amplitude_previous - class_icr.moving_average_amplitude

        return amplitude_change


    '''
    @function _calculate_stdd_on_baseline
    @param[in] class_icr - output from .MES file
    @param[in] point one - First point for stdd calculations
    @param[in] point two - Second point for stdd calculations    
    @param[in] threshold - Max acceptable stdd   
    @param[in] spectro_data_average - calculated average around the pixel of interest
    @return drop - difference between two consecutive moving average amplitudes
    '''

    def _calculate_stdd_on_baseline(self, point_one, point_two, threshold, class_icr, spectro_data_average):

        stdd_check = False

        T0_index = class_icr.T0_index
        T100_index = class_icr.T100_index

        # point_one and poinw_two is a percenatge between T0 and T100
        num_samples_from_T0_to_T100 = T100_index - T0_index
        percentage_factor = num_samples_from_T0_to_T100/100.0

        start_stdd_index = int(special_round(point_one*percentage_factor + T0_index))
        stop_stdd_index = int(special_round(point_two*percentage_factor + T0_index))

        baseline_data = spectro_data_average[start_stdd_index:stop_stdd_index + 1]

        baseline_stdd = np.std(baseline_data)

        if (baseline_stdd <= threshold):
            stdd_check = True
            self.logging.info('STDD START index (based on % given): {}'.format(start_stdd_index))
            self.logging.info('STDD START index (based on % given): {}'.format(stop_stdd_index))
            self.logging.info('STDD expected: {}'.format(threshold))
            self.logging.info('STDD calculated: {0:.6f}'.format(baseline_stdd))
        else:
            self.logging.info('ERROR_STDD_ON_BASELINE_FAILED')

        return stdd_check


    '''
    @function find_TS
    @param[in] class_icr - output from .MES file
    @param[in] spectro_data_average -  calculated average around the pixel of interest
    @return bool True/False and scanIndexAt_TS
    '''

    def _find_TS(self, class_icr, spectro_data_average):
        # Find TS - where the difference in moving average pixel amplitude is greater than 30 points
        # Or the time for finding TS has passed
        find_TS = False

        sample_interval_seconds = class_icr.sample_interval_second
        tick_down_timer = (int(CLOT_TIMEOUT))/sample_interval_seconds
        minimum_drop_amplitude = class_icr.minimum_drop_amplitude

        for scan_index in range(0, spectro_data_average.size-1, 1):
            amplitude_change = self._calculate_amplitude_change(class_icr, scan_index, spectro_data_average)
            if scan_index >= 10:
                if amplitude_change > minimum_drop_amplitude:
                    class_icr.TS_index = scan_index
                    class_icr.TS_amplitude = spectro_data_average[scan_index].item()
                    find_TS = True
                    break
                elif tick_down_timer == 0:
                    class_icr.TS_index = 0
                    class_icr.TS_amplitude = 0.0
                    break
                tick_down_timer -= 1

        return find_TS


    '''
    @function find_T0
    @param[in] class_icr - output from .MES file
    @param[in] spectro_data_average calculated average around the pixel of interest
    @return bool True/False and scanIndexAt_T0
    '''

    def _find_T0(self, class_icr, spectro_data_average):
        # Find T0 - where the difference in moving average pixel amplitude is less than 30 points
        # Or the time for finding T0 has passed
        find_T0 = False

        sample_interval_seconds = class_icr.sample_interval_second
        tick_down_timer = (int(CLOT_TIMEOUT))/sample_interval_seconds
        minimum_drop_amplitude = class_icr.minimum_drop_amplitude
        start_index = class_icr.TS_index + 1
        end_index = int(class_icr.TS_index + tick_down_timer)

        for scan_index in range(start_index, end_index):
            amplitude_change = self._calculate_amplitude_change(class_icr, scan_index, spectro_data_average)
            if amplitude_change < minimum_drop_amplitude:
                class_icr.T0_index = scan_index
                class_icr.T0_amplitude = spectro_data_average[scan_index].item()
                find_T0 = True
                break
            elif tick_down_timer == 0:
                class_icr.T0_index = 0
                class_icr.T0_amplitude = 0.0
                break
            tick_down_timer -= 1

        return find_T0


    '''
    @function find_T100
    @param[in] class_icr - output from .MES file
    @param[in] spectro_data_average - calculated average around the pixel of interest
    @return bool True/False and scanIndexAt_T100
    '''

    def _find_T100(self, class_icr, spectro_data_average):
        # Find T100 - where the difference in average pixel amplitude is greater than 1000
        find_T100 = False

        T100_rise_amplitude = class_icr.T100_rise_amplitude
        start_index = class_icr.T0_index + 1
        end_index = spectro_data_average.size - 1

        for scan_index in range(start_index, end_index):
            amplitude_risen = spectro_data_average[scan_index] - spectro_data_average[class_icr.T0_index]
            if amplitude_risen >= T100_rise_amplitude:
                class_icr.T100_index = scan_index
                class_icr.T100_amplitude = spectro_data_average[scan_index].item()
                find_T100 = True
                break

        if not find_T100:
            class_icr.T100_index = 0
            class_icr.T100_amplitude = 0.0

        return find_T100


    '''
    @function check_T100_not_found
    @param[in] spectro_data_average - calculated average around the pixel of interest
    @return bool True/False if instrument recorded up to 1700 scans after T100 not found
    '''

    def _check_T100_not_found(self, spectro_data_average):

        check_T100 = False

        num_scans_recorded = len(spectro_data_average)
        num_scans = 1700

        if (num_scans_recorded == num_scans):
            check_T100 = True
            self.logging.info('{} spectra have been completed.'.format(num_scans_recorded))
        else:
            self.logging.info('{} spectra recorded, should have recorded {} scans'.format(num_scans_recorded, num_scans))

        return check_T100


    '''
    @function find_TFinish
    @param[in] class_icr - output from .MES file
    @param[in] spectro_data_average - calculated average around the pixel of interest
    @return bool True/False and scanIndexAt_TFinish
    '''

    def _find_TFinish(self, class_icr, spectro_data_average):
        # Find TFinish - where the difference in average pixel amplitude is greater than 17000
        # or 300 samples have been taken since finding T100
        find_TFinish = False

        final_scan_index = class_icr.T100_index + class_icr.clot_number_samples
        final_rise_amplitude = class_icr.final_rise_amplitude
        start_index = class_icr.T100_index + 1
        end_index = final_scan_index + 1

        for scan_index in range(start_index, end_index):
            amplitude_risen = spectro_data_average[scan_index] - spectro_data_average[class_icr.T0_index]
            if ((amplitude_risen >= final_rise_amplitude) or (scan_index >= final_scan_index)):
                class_icr.TFinish_index = scan_index
                class_icr.TFinish_amplitude = spectro_data_average[scan_index].item()
                find_TFinish = True
                break

        if not find_TFinish:
            class_icr.TFinish_index = 0
            class_icr.TFinish_amplitude = 0.0

        return find_TFinish


    '''
    @function check_TFinish
    @param[in] class_icr - output from .MES file
    @return bool True/False - 30 sec passed since finding T100
    '''

    def _check_TFinish(self, class_icr):

        check_TFinish = False

        T100_index = class_icr.T100_index
        TFinish_index = class_icr.TFinish_index
        T100_amplitude = class_icr.T100_amplitude
        TFinish_amplitude = class_icr.TFinish_amplitude

        time_passed = class_icr.clot_number_samples
        post_T100_amplitude = class_icr.final_rise_amplitude

        time_difference = TFinish_index - T100_index
        amplitude_difference = TFinish_amplitude - T100_amplitude
        if ((time_difference == time_passed) and (amplitude_difference < post_T100_amplitude)):
            time_difference_sec = time_difference/10
            check_TFinish = True

        self.logging.info('Recorded for {} s after finding T100'.format(time_difference_sec))
        self.logging.info('Amplitude risen from T100 {}'.format(amplitude_difference))

        return check_TFinish


    '''
    @function calc_linear_regression
    @param[in] x_values
    @param[in] y_values
    @return linearRegression(slope, intercept, r_value, p_value, std_err)
    '''

    def _calculate_linear_regression(self, x_values, y_values):

        # Ensure input arrays are numpy arrays with float32 type
        x = np.asarray(x_values, dtype=np.float32)
        y = np.asarray(y_values, dtype=np.float32)

        # Calculate the regression parameters
        A = np.vstack([x, np.ones(len(x), dtype=np.float32)]).T
        slope, intercept = np.linalg.lstsq(A, y, rcond=None)[0].astype(np.float32)

        # Calculate the correlation coefficient
        r_value = np.corrcoef(x, y)[0, 1].astype(np.float32)

        linear_regression = self.linear_regression(slope, intercept, r_value, None, None)

        return linear_regression


    '''
    @function calculate_baseline
    @param[in] class_icr - output from .MES file
    @param[in] spectro_data_average - calculated average around the pixel of interest
    @return linearRegression
    '''

    def _calculate_baseline(self, class_icr, spectro_data_average):
        # Baseline goes from T35 (35% between T0 and T100) to T65 (65% between T0 and T100)
        # Linear regression is performed on the data lying between T35 and T65
        num_samples_from_T0_to_T100 = 1 + (class_icr.T100_index - class_icr.T0_index)
        regression_half_percent = 50

        class_icr.regression_start_index = class_icr.T0_index + ((num_samples_from_T0_to_T100 * class_icr.regression_start_percent) // 100)
        class_icr.regression_end_index = class_icr.T0_index + ((num_samples_from_T0_to_T100 * class_icr.regression_end_percent) // 100)
        class_icr.regression_half_index = class_icr.T0_index + ((num_samples_from_T0_to_T100 * regression_half_percent) // 100)
        self.logging.info(f"DBG: class_icr.regression_start_index={class_icr.regression_start_index}")
        self.logging.info(f"DBG: class_icr.regression_end_index={class_icr.regression_end_index}")

        num_samples_from_T35_to_T65 = 1 + (class_icr.regression_end_index - class_icr.regression_start_index)

        x_values = np.arange(num_samples_from_T35_to_T65)

        y_values = spectro_data_average[class_icr.regression_start_index:class_icr.regression_end_index + 1]

        linear_regression = self._calculate_linear_regression(x_values, y_values)

        return linear_regression

    '''
    @function calculate_clot_time_slope
    @param[in] threshold - slope max threshold
    @param[in] point_two - check is from clot to point two
    @param[in] class_icr - output from .MES file
    @return True/False
    '''

    def _calculate_clot_time_slope(self, threshold, point_two, class_icr, spectro_data_average):

        slope_check = False

        TClot_index = class_icr.TClot_index
        TFinish_index = class_icr.TFinish_index
        num_samples_from_clot_to_point_two = 1 + (point_two - TClot_index)

        x_values = np.arange(num_samples_from_clot_to_point_two)
        y_values = spectro_data_average[TClot_index:point_two + 1]


        if ((num_samples_from_clot_to_point_two < TFinish_index) and (point_two <= TFinish_index)):
            linear_regression = self._calculate_linear_regression(x_values, y_values)
            slope = linear_regression.slope
            if (slope < threshold):
                self.logging.info('ERROR_SLOPE_THRESHOLD_CHECK_FAILED: slope={:.2f}, threshold={}'.format(slope, threshold))
            else:
                slope_check = True
                self.logging.info('Calculated slope: {0:.6f}'.format(slope))
                self.logging.info('Threshold: {}'.format(threshold))
                self.logging.info('TClot_index: {}'.format(TClot_index))
                self.logging.info('TFinish_index: {}'.format(TFinish_index))
                self.logging.info('PointTwo_index = {}'.format(point_two))
        else:
            self.logging.info('Clot Time Slope Check: FAILED')

        return slope_check


    '''
    @function calculate_baseline
    @param[in] class_icr - output from .MES file
    @param[in] LinearRegression
    @param[in] spectro_data_average - calculated average around the pixel of interest
    @return ClotTimeSecond - calculated clot time in s
    '''

    def _calculate_clot_time(self, class_icr, spectro_data_average):
        # Offset is calculated using regression coefficients
        # The offset is then subtracted from the average pixel amplitudes in the regression region
        # Once the amplitude rises over the clot threshold - clot time has been found
        clot_time = False

        linear_regression = self._calculate_baseline(self.ICR, spectro_data_average)

        # Determine clot time index
        class_icr.slope = linear_regression.slope
        class_icr.intercept = linear_regression.intercept

        slope = class_icr.slope
        intercept = class_icr.intercept
        self.logging.info(f"DBG: intercept={intercept} slope={slope}")
        clot_threshold_amplitude = class_icr.clot_threshold_amplitude

        end_index = spectro_data_average.size - 1
        start_regression_index = class_icr.regression_start_index
        start_search_index = class_icr.regression_end_index

        clot_amplitudes = spectro_data_average[start_regression_index:end_index]
        num_data_points_in_array = end_index - start_regression_index

        search_index = 1 + (start_search_index - start_regression_index)

        while search_index < num_data_points_in_array:
            amplitude_offset = intercept + search_index * slope
            signal_amplitude = clot_amplitudes[search_index] - amplitude_offset
            if signal_amplitude > clot_threshold_amplitude:
                class_icr.signal_amplitude_above_baseline = signal_amplitude
                search_index_at_clot = search_index
                clot_time = True
                break
 
            search_index += 1

        # Threshold crossed. Clot index is relative to current array.
        if clot_time:
            # Calculate pre clot time average on 5 previous points for spike check
            signal_amplitude_ab = 0
            
            for item in range(1,6):
                offset = intercept+(search_index_at_clot - item)*slope
                index = search_index_at_clot - item
                signal_amplitude_ab += (clot_amplitudes[index].item() - offset)

            class_icr.pre_clot_average = signal_amplitude_ab/5
            
            # Convert the index where clot time was found to absolute index - relative to start of regression
            scan_index = search_index_at_clot + start_regression_index
            class_icr.TClot_index = int(scan_index)
            class_icr.TClot_amplitude = spectro_data_average[scan_index].item()

            # To get actual clot time - subtract the T0 time.
            scan_index_at_clot = scan_index - class_icr.T0_index

            # To get clot time in seconds
            class_icr.clot_time_value = scan_index_at_clot * class_icr.sample_interval_second

        else:
            class_icr.TClot_index = 0
            class_icr.Tclot_amplitude = 0.0
            class_icr.clot_time_value = np.nan

        self.logging.info('calc status TClot is: {}'.format(clot_time))

        return clot_time


    '''
    @function clot_time_equal
    @param[in] class_icr - output from .MES file/calculations
    @param[in] class_uut - output from .MES file/calculations
    @return bool whether the difference between clot time from the instrument and calculated is less than the tolerance
    '''

    def _clot_time_equal(self, class_icr, class_uut):
        # Check if clot time calculated matches the clot time from UUT
        clot_same = False

        clot_time_UUT = float(class_uut.clot_time_value)
        
        clot_time_ICR = float(class_icr.clot_time_value)

        calc_difference = abs(clot_time_UUT - clot_time_ICR)

        if calc_difference < float(TOLERANCE):
            clot_same = True

        self.logging.info('ICR RESULT ClotTime = {} s'.format(class_icr.clot_time_value))
        self.logging.info('UUT RESULT ClotTime = {} s'.format(class_uut.clot_time_value))
        self.logging.info('Clot Time difference = {}'.format(calc_difference))

        self.logging.info('calc status TClot Equal is : {}'.format(clot_same))

        return clot_same


    '''
    @function calculate_calibrated_HCT_value
    @param[in] class_comp - compensation params from .MES file/calculations
    @return bool whether calibrated HCT value was found or not
    '''

    def _calculate_calibrated_HCT_value(self, class_uut, class_comp):
        HCT_value_same = False
        HCT_raw_value = class_uut.HCT_raw_value
        HCT_value = class_uut.HCT_value

        calculation_params = class_comp.HCT_cal_values
        conv_factor = calculation_params[0]
        x0 = calculation_params[1]
        yint0 = calculation_params[2]

        x1 = calculation_params[3]
        yint1 = calculation_params[4]

        if conv_factor != 0:
            y0 = yint0/conv_factor
            y1 = yint1/conv_factor

            slope = (y1 - y0)/(x1 - x0)
            intercept = y0

            calibrated_HCT_value = slope*HCT_raw_value + intercept

            if (abs(calibrated_HCT_value - HCT_value) < TOLERANCE):
                HCT_value_same = True
        else:
            self.logging.info('ERROR: Can Not Divide by zero')

        return HCT_value_same


    '''
    @function calculate_uncompensated_INR
    @param[in] class_icr - output from .MES file/calculations
    @param[in] class_uut - output from .MES file/calculations
    @param[in] class_comp - compensation params from .MES file/calculations
    @return bool whether uncompensated INR value was found or not
    '''

    def _calculate_uncompensated_INR(self, class_icr, class_uut, class_comp):
        # Uncompensated INR value is calculated from clot time
        # interpolated using calibration curve values found in the lot file
        INR_raw = False

        calculation_params = class_comp.INR_cal_values
        conv_factor = calculation_params[0]
        x0 = calculation_params[1]
        yint0 = calculation_params[2]

        x1 = calculation_params[3]
        yint1 = calculation_params[4]

        if conv_factor != 0:
            INR_raw = True
            y0 = yint0/conv_factor
            y1 = yint1/conv_factor

            slope = (y1 - y0)/(x1 - x0)
            intercept = y0

            INR_uncompensated = slope*class_icr.clot_time_value + intercept

            class_icr.INR_uncompensated_value = INR_uncompensated
        else:
            self.logging.info('ERROR: Can Not Divide by zero')

        self.logging.info('ICR INR (Uncompensated) = {0:.3f}'.format(class_icr.INR_uncompensated_value))
        self.logging.info('UUT INR (Uncompensated) = {}'.format(class_uut.INR_uncompensated_value))

        self.logging.info('calc status INR uncompensated is: {}'.format(INR_raw))

        return INR_raw


    '''
    @function calculate_comp_factor
    @param[in] class_icr - output from .MES file/calculations
    @param[in] class_uut - output from .MES file/calculations
    @param[in] class_comp - compensation params from .MES file/calculations
    @param[in] sample_type - Fingerstick/Plasma
    @return bool whether compensation Factor was calculated or not
    '''

    def _calculate_comp_factor(self, class_icr, class_uut, class_comp):
        # Compensation factor depends on the sample
        # If the sample is plasma the compensation factor is 1
        # If the sample is blood the compensation factor depends on the HCT% value
        calc_comp_factor = False

        sample_type = class_icr.sample_type

        HCT_value = float(class_uut.HCT_value)
        threshold_1 = float(class_comp.threshold_low)
        threshold_2 = float(class_comp.threshold_high)
        mid_point = (threshold_1 + threshold_2)/2.0
        uncorrected_result = 1.0

        slope_low = float(class_comp.compensation_slope_low)
        slope_mid = float(class_comp.compensation_slope_mid)
        slope_high = float(class_comp.compensation_slope_high)

        if sample_type == PLASMA:
            comp_factor = 1
            calc_comp_factor = True
        else:
            # LOW ZONE
            if HCT_value < threshold_1:
                mid_zone_offset = (mid_point - threshold_1)*uncorrected_result*slope_mid
                zone_specific = (threshold_1 - HCT_value)*uncorrected_result*slope_low
                comp_factor = uncorrected_result + mid_zone_offset + zone_specific
                calc_comp_factor = True
            # HIGH ZONE
            elif threshold_2 < HCT_value:
                mid_zone_offset = (mid_point - threshold_1)*uncorrected_result*slope_mid
                zone_specific = (threshold_2 - HCT_value)*uncorrected_result*slope_high
                comp_factor = uncorrected_result - mid_zone_offset + zone_specific
                calc_comp_factor = True
            #] MID ZONE
            else:
                mid_zone_offset = 0.0
                zone_specific = (mid_point - HCT_value)*uncorrected_result*slope_mid
                comp_factor = uncorrected_result + mid_zone_offset + zone_specific
                calc_comp_factor = True

        class_icr.HCT_compensation_factor_value = comp_factor

        self.logging.info('ICR Compensation Factor = {0:.5f}'.format(class_icr.HCT_compensation_factor_value))
        self.logging.info('UUT Compensation Factor = {}'.format(class_uut.HCT_compensation_factor_value))

        self.logging.info('calc status Compensation Factor is: {}'.format(calc_comp_factor))

        return calc_comp_factor


    '''
    @function calculate_INR_value
    @param[in] class_icr - output from .MES file/calculations
    @param[in] class_uut - output from .MES file/calculations
    @return bool whether INR value was found and whether the difference is under INR_tolerance
    '''

    def _calculate_INR_value(self, class_icr, class_uut):
        # INR value is calculated by multiplying uncompensated INR value with the compensation factor
        INR_same = False

        INR_tolerance = float(TOLERANCE)/100
        INR_uncompensated = class_icr.INR_uncompensated_value
        comp_factor = class_icr.HCT_compensation_factor_value
        INR_value_UUT = class_uut.INR_value

        INR_value = INR_uncompensated * comp_factor
        class_icr.INR_value = INR_value

        calc_difference = abs(INR_value_UUT - INR_value)

        if calc_difference < INR_tolerance:
            INR_same = True

        self.logging.info('ICR INR Value = {0:.3f}'.format(class_icr.INR_value))
        self.logging.info('UUT INR Value = {}'.format(class_uut.INR_value))
        self.logging.info('INR difference = {}'.format(calc_difference))

        self.logging.info('calc status INR Value is: {}\n'.format(INR_same))

        return INR_same


    '''
    @function check_sample
    @param[in] class_icr - output from .MES file/calculations
    @param[in] class_uut - output from .MES file/calculations (unit under test)
    @return bool whether HCT value matches the sample type selected
    '''
    def _check_sample(self, class_icr, class_uut):
        # Check if the sample chosen matches the HCT% value measured by the instrument
        sample_check = False

        sample_type = class_icr.sample_type
        max_blood_threshold = class_icr.max_threshold
        blood_threshold = class_icr.blood_threshold
        max_plasma_threshold = class_icr.plasma_threshold
        plasma_threshold = 0.0

        HCT_value = class_uut.HCT_value

        if ((sample_type == FINGER_STICK_BLOOD) and (blood_threshold <= HCT_value <= max_blood_threshold)):
            sample_check = True
        elif ((sample_type == PLASMA) and (plasma_threshold <= HCT_value <= max_plasma_threshold)):
            sample_check = True
        else:
            self.logging.info('Wrong Sample Applied')

        return sample_check


    '''
    @function check_calc_status
    @param[in] class_icr - output from .MES file/calculations
    @param[in] class_uut - output from .MES file/calculations
    @param[in] function - function to check status on
    @param[in] value - value to check on
    @return bool whether the value was found or not
    '''

    def _check_calc_status(self, class_icr, class_uut, function, value):
        # Check if the calculations from spectral data match results from UUT
        amplitude_tolerance = 0.2

        index = (value, 'index')
        index = '_'.join(index)

        amplitude = (value, 'amplitude')
        amplitude = '_'.join(amplitude)

        icr_index = getattr(class_icr, index)
        icr_amplitude = getattr(class_icr, amplitude)
        icr_amplitude = special_round(icr_amplitude, 1)

        uut_index = getattr(class_uut, index)
        uut_amplitude = getattr(class_uut, amplitude)
        uut_amplitude = special_round(uut_amplitude, 1)

        calc_status = function

        self.logging.info('ICR {0} = {1}'.format(index, icr_index))
        self.logging.info('UUT {0} = {1}'.format(index, uut_index))
        self.logging.info('ICR {0} = {1}'.format(amplitude, icr_amplitude))
        self.logging.info('UUT {0} = {1}'.format(amplitude, uut_amplitude))

        amplitude_difference = abs(uut_amplitude - icr_amplitude)

        if calc_status :
            if ((icr_index == uut_index) and (amplitude_difference <= amplitude_tolerance)):
                check_same = True
            else:
                check_same = False
        else:
            check_same = False
            
            
 
        self.logging.info('calc status {0}: {1}'.format(value, check_same))

        return check_same


    '''
    @function download_and_parse_auditlog_file
    @return downloads the newest .MES file created and parses the file
    '''

    def parse_audit_log_file(self, expect_error=False):

        # Get the last audit file from the logfiles dir and extract the result information from it
        # Get the latest .MES file from the logfiles directory

        audit_log_status = False
        MES_file_name = self.get_highest_MES_file_name()
        self.logging.info('.MES file name = %s' % (MES_file_name))

        if MES_file_name >= 0:
            calc_status = True
        else:
            self.logging.info('.MES file name not found FAIL')
            audit_log_status = False
            calc_status = False
            

        if calc_status:
            FS = AuditLogFile(AUDITLOG, MES_file_name)

            self.comp_params.threshold_low = FS.get_float('Threshold 1  (low)')
            self.comp_params.threshold_high = FS.get_float('Threshold 2  (high)')
            self.comp_params.compensation_slope_low = FS.get_float('CompensationRegionSlope (low)')
            self.comp_params.compensation_slope_mid = FS.get_float('CompensationRegionSlope (mid)')
            self.comp_params.compensation_slope_high = FS.get_float('CompensationRegionSlope (high)')
            self.comp_params.INR_cal_values = FS.get_INR_LUT()
            self.comp_params.HCT_cal_values = FS.get_HCT_LUT()

            self.ICR.sample_type = FS.get_string('SampleType : ')
            self.ICR.max_threshold = FS.get_float('Max Blood Threshold')
            self.ICR.blood_threshold = FS.get_float('Whole Blood Threshold')
            self.ICR.plasma_threshold = FS.get_float('Plasma Threshold')

            self.ICR.half_bin_width = FS.get_int('pixelBinHalfWidth')
            self.ICR.combination_method = FS.get_int('eCombinationMethod')
            self.ICR.sample_interval_second = FS.get_float('sampleIntervalSeconds')
            self.ICR.minimum_drop_amplitude = FS.get_float('minimumDropAmplitude')
            self.ICR.regression_start_percent = FS.get_int('calculationStartPercent')
            self.ICR.regression_end_percent = FS.get_int('calculationEndPercent')
            self.ICR.moving_average_length = FS.get_int('movingAverageLength')
            self.ICR.clot_threshold_amplitude = FS.get_float('clotThresholdAmplitude')
            self.ICR.final_rise_amplitude = FS.get_float('postT100AcqRiseAmplitude')
            self.ICR.clot_number_samples = FS.get_int('postT100ClotNumberSamples')
            self.ICR.T100_rise_amplitude = 1000.0
            self.ICR.centre_wavelength_index = FS.get_int('centreWavelengthIndex')
            self.ICR.centre_wavelength = FS.get_float('centreWavelength ')

            self.UUT.TS_index = FS.get_int('scanIndexAt_TS')
            self.UUT.TS_amplitude = FS.get_float('amplitude_TS')
            self.UUT.T0_index = FS.get_int('scanIndexAt_T0')
            self.UUT.T0_amplitude = FS.get_float('amplitude_T0')
            self.UUT.regression_start_index = FS.get_int('scanIndexAt_TRegressionCalcStart')
            self.UUT.regression_end_index = FS.get_int('scanIndexAt_TRegressionCalcEnd')
            self.UUT.intercept = FS.get_float('intercept')
            self.UUT.slope = FS.get_float('slope')
            self.UUT.T100_index = FS.get_int('scanIndexAt_T100')
            self.UUT.T100_amplitude = FS.get_float('amplitude_T100')
            self.UUT.TFinish_index = FS.get_int('scanIndexAt_TFinish')
            self.UUT.TFinish_amplitude = FS.get_float('amplitude_TFinish')
            self.UUT.TClot_index = FS.get_int('scanIndexAt_Clot')
            self.UUT.TClot_amplitude = FS.get_float('amplitude_Clot')

            if ((self.UUT.TS_index != 0) and (self.UUT.T0_index != 0) and (self.UUT.T100_index != 0)) and (not expect_error):

                self.UUT.clot_time_value = FS.get_float('ClotTime')
                self.UUT.HCT_raw_value = FS.hct_percent_raw_value()
                self.UUT.HCT_value = FS.hct_percent_value()
                self.UUT.HCT_compensation_factor_value = FS.get_float('Factor applied')
                self.UUT.INR_uncompensated_value = FS.get_float('INR (Uncompensated)')
                self.UUT.INR_value = FS.get_float('INR                  =')
            else:
                self.UUT.clot_time_value = FS.get_string('ClotTime')
                self.UUT.HCT_value = 0.0
                self.UUT.HCT_compensation_factor_value = 0.0
                self.UUT.INR_uncompensated_value = 0.0
                self.UUT.INR_value = 0.0

            if ((self.UUT.TS_amplitude < 0) or (self.UUT.T0_amplitude < 0) or (self.UUT.T100_amplitude < 0)):
                audit_log_status = False
                status = False
                # Gets the spectra readings from the buffer and returns data as a list of lists
                try:
                    status, spdg_data = self.get_spdg()
                except Exception as e:
                    self.logging.exception(e)
                    self.logging.info('Getting spectra readings from buffer - FAIL')
                    status = False
                # Creates spdg.csv file from the spectra data that can be analysed
                if status:
                    try:
                        self.transpose_spdg(spdg_data)
                    except Exception as e:
                        self.logging.exception(e)
                        self.logging.info('Creating spdg.csv file from spectra readings - FAIL')

                self.logging.info('ERROR: Found negative amplitude')
            else:
                audit_log_status = True

        return audit_log_status


    def _verify_requirements(self, class_icr, class_uut):

        verify = False

        self.logging.info('Verifying TS is not assessed until datapoint 11')
        self.logging.info('TS index = {}'. format(class_icr.TS_index))

        if ((int(class_icr.TS_index) >= 11) and (int(class_uut.TS_index) >= 11)):
            verify = True
            self.logging.info('INRP 082 verified\n')
        else:
            self.logging.info('INRP 082 FAIL\n')

        self.logging.info('Verifying 4 pixels each side of the centre')
        self.logging.info('Pixels on each side of the centre = {}'.format(class_icr.half_bin_width))

        if (class_icr.half_bin_width == 4):
            verify = True
            self.logging.info('INRP 079 verified\n')
        else:
            verify = False
            self.logging.info('INRP 079 FAIL\n')

        self.logging.info('Verifying centre wavelength of 530 nm')
        self.logging.info('Centre Wavelength = {}'.format(class_icr.centre_wavelength))

        if (529 <= math.floor(class_icr.centre_wavelength) <= 531):
            verify = True
            self.logging.info('INRP 079 verified\n')
        else:
            verify = False
            self.logging.info('INRP 079 FAIL\n')

        self.logging.info('Verifying INR Algorithm Changes: {}\n'.format(verify))

        return verify


    '''
    @function identify_spike
    @param[in] class_icr - output from .MES file
    @param [in] spectro_data_average - calculated average around the pixel of interest
    @return bool True/False
    '''

    def _verify_spike_status(self, class_icr, spectro_data_average, expect_spike=False, average=False):
        
        verify_spike = False
        is_spike = False
        TCLOT_MAX = 300
        TCLOT_MIN = 200

        clot_amplitude_above_baseline = class_icr.signal_amplitude_above_baseline
                 
        pre_clot_time_average = class_icr.pre_clot_average  
             
        if (clot_amplitude_above_baseline > TCLOT_MAX) or (clot_amplitude_above_baseline > 2*pre_clot_time_average):
            is_spike = True
            
        self.logging.info('Twice pre clot time average on five points is: {}'.format(2*pre_clot_time_average))
        self.logging.info('is spike is:{}'.format(is_spike))
        self.logging.info('clot time amplitude above baseline is:{}'.format(clot_amplitude_above_baseline))
            
        if expect_spike and is_spike and not average and clot_amplitude_above_baseline>TCLOT_MAX:
            verify_spike = True
            
        elif expect_spike and is_spike and average and clot_amplitude_above_baseline<TCLOT_MAX and clot_amplitude_above_baseline>TCLOT_MIN:
            verify_spike = True
            
        elif expect_spike and not is_spike:
            verify_spike = False
            
        elif not expect_spike  and is_spike:
            verify_spike = False
            
        elif not expect_spike and not is_spike:
            verify_spike = True

        return verify_spike


    def _perform_inr_calcluation_steps(self, calc_status,
                                       exit_after_step=None,
                                       verify_TFinish=False,
                                       calibrate_hct=True,
                                       clotTime_only=False,
                                       expect_spike=False,
                                       average=False,
                                       point_one_stdd=None,
                                       point_two_stdd=None,
                                       threshold_stdd=None,
                                       point_two_slope=None,
                                       threshold_slope=None,
                                       verify_changes=False):
        '''
        1-a) Gets the spectra readings from the buffer and returns data as a list of lists
          b) Creates spdg.csv file from the spectra data that can be analysed

        2-a) Extract useful data for INR calculations
          b) Average over useful data

        3-a) Calculate TS from the average spectro data
          b) Calculate T0 from the average spectro data
          c) Calculate  T100 from average spectro data
          d) Calculate  TFinish from average spectro data
          e) Check TFinish (conditional)

        4-a} Calculate Clot Time
          b} Verify Spike Status
          c} Check if Clot Time is calculated correctly

        5  } Check if HCT value is calibrated correctly by using HCT LUT

        6  ) Check if sample applied matches HCT value

        7-a) Calculate uncompensated INR value by using INR LUT
          b) Calculate compensation factor
          c) Calculate INR value and check if INR value is calculated correctly

        Verifying INR Algorithm Changes
        '''
        spectro_data_average = None
        try:
            if calc_status:
                #1-a) Gets the spectra readings from the buffer and returns data as a list of lists
                this_step = 'Getting spectra readings from buffer'
                calc_status, spdg_data = self.get_spdg()
                if exit_after_step == this_step:
                    return calc_status, spectro_data_average

            if calc_status:
                # 1-b) Creates spdg.csv file from the spectra data that can be analysed
                this_step = 'Creating spdg.csv file from spectra readings'
                self.transpose_spdg(spdg_data)
                if exit_after_step == this_step: return calc_status, spectro_data_average

                # 2-a) Extract useful data for INR calculations
                this_step = 'Extracting data'
                useful_data = self._extract_data_for_INR_calculations(self.ICR, spdg_data)
                if exit_after_step == this_step: return calc_status, spectro_data_average
   
                # 2-b) Average over useful data
                this_step = 'Data Averaged'
                spectro_data_average = self._calculate_spectral_data_average(SPECTRO_BIN_MEAN, useful_data)
                if exit_after_step == this_step: return calc_status, spectro_data_average
   
                # 3-a) Calculate TS from the average spectro data
                this_step = 'Finding TS'
                calc_status = self._check_calc_status(self.ICR, self.UUT, self._find_TS(self.ICR, spectro_data_average), 'TS')
                if exit_after_step == this_step: return calc_status, spectro_data_average
   
                # 3-b) Calculate T0 from the average spectro data
            if calc_status:
                this_step = 'Finding T0'
                calc_status = self._check_calc_status(self.ICR, self.UUT, self._find_T0(self.ICR, spectro_data_average), 'T0')
                if exit_after_step == this_step: return calc_status, spectro_data_average
   
        # 3-c) Calculate  T100 from average spectro data
            if calc_status:
                this_step = 'Finding T100'
                calc_status = self._check_calc_status(self.ICR, self.UUT, self._find_T100(self.ICR, spectro_data_average), 'T100')
                if exit_after_step == this_step: return calc_status, spectro_data_average
   
        # 3-d) Calculate  TFinish from average spectro data
            if calc_status:
                this_step = 'Finding TFinish'
                calc_status = self._check_calc_status(self.ICR, self.UUT, self._find_TFinish(self.ICR, spectro_data_average), 'TFinish')
                if exit_after_step == this_step: return calc_status, spectro_data_average

        # 3-e) Check TFinish
            if calc_status and verify_TFinish:
                this_step = 'INRP 094'
                calc_status = self._check_TFinish(self.ICR)
                if exit_after_step == this_step: return calc_status, spectro_data_average
         
        # 4-a} Calculate Clot Time
            if calc_status:
                this_step = 'Finding TClot'
                calc_status = self._check_calc_status(self.ICR, self.UUT, self._calculate_clot_time(self.ICR, spectro_data_average), 'TClot')
                if exit_after_step == this_step: return calc_status, spectro_data_average
                   
        # 4-b} Verify Spike Status
            if calc_status or (not calc_status and expect_spike):
                this_step = 'Verifying Spike'
                calc_status = self._verify_spike_status(self.ICR, spectro_data_average, expect_spike, average)
                if exit_after_step == this_step: return calc_status, spectro_data_average
                   
            if expect_spike:
                self.logging.info('final calc status is:{}'.format(calc_status))
                return calc_status, spectro_data_average
   
        # 4-c} Check if Clot Time is calculated correctly
            if calc_status:
                this_step = 'Clot Time Calculations Equal'
                calc_status = self._clot_time_equal(self.ICR, self.UUT)
                if exit_after_step == this_step: return calc_status, spectro_data_average

   
        # 5} Check if HCT value is calibrated correctly by using HCT LUT
            if calc_status and calibrate_hct:
                this_step = 'Calibrating HCT value'
                calc_status = self._calculate_calibrated_HCT_value(self.UUT, self.comp_params)
                if exit_after_step == this_step: return calc_status, spectro_data_average

   
        # 6) Check if sample applied matches HCT value
            if calc_status:
                this_step = 'Sample Check'
                calc_status = self._check_sample(self.ICR, self.UUT)
                if exit_after_step == this_step: return calc_status, spectro_data_average
   
            if clotTime_only:
                self.logging.info('final calc status is:{}'.format(calc_status))
                return calc_status, spectro_data_average
   
        # 7-a) Calculate uncompensated INR value by using INR LUT
            if calc_status:
                this_step = 'Finding INR Uncompensated'
                calc_status = self._calculate_uncompensated_INR(self.ICR, self.UUT, self.comp_params)
                if exit_after_step == this_step: return calc_status, spectro_data_average
   
        # 7-b) Calculate compensation factor
            if calc_status:
                this_step = 'Finding Compensation Factor'
                calc_status = self._calculate_comp_factor(self.ICR, self.UUT, self.comp_params)
                if exit_after_step == this_step: return calc_status, spectro_data_average
   
        # 7-c) Calculate INR value and check if INR value is calculated correctly
            if calc_status:
                this_step = 'Finding INR Value'
                calc_status = self._calculate_INR_value(self.ICR, self.UUT)
                if exit_after_step == this_step: return calc_status, spectro_data_average

        # Verifying INR Algorithm Changes
            if verify_changes and calc_status:
                this_step = 'Verifying INR Algorithm Changes'
                self.logging.info('******************** VERIFYING INR ALGORITHM CHANGES *****************************\n')

                calc_status = self._verify_requirements(self.ICR, self.UUT)

                self.logging.info('Calculating STDD from pointOne = {} and pointTwo = {}'.format(point_one_stdd, point_two_stdd))

                calc_status = self._calculate_stdd_on_baseline(point_one_stdd, point_two_stdd, threshold_stdd, self.ICR, spectro_data_average)

                self.logging.info('Calculating STDD on Baseline: {}\n'.format(calc_status))

                self.logging.info('Clot Time Threshold Check from TClot_index = {} and pointTwo = {}'.format(self.ICR.TClot_index, point_two_slope))

                check_status = self._calculate_clot_time_slope(threshold_slope, point_two_slope, self.ICR, spectro_data_average)

                self.logging.info('Clot TIme Slope Check: {}\n'.format(check_status))

        except Exception as e:
            self.logging.exception(e)
            self.logging.info('{} - FAIL'.format(this_step))
            calc_status = False

        self.logging.info('final calc status is:{}'.format(calc_status))
        return calc_status, spectro_data_average



    def _perform_steps_1a_to_3a(self, calc_status, **kwargs):
        return self._perform_inr_calcluation_steps(calc_status, exit_after_step='Finding TS', *(kwargs))


    def _perform_steps_1a_to_3c(self, calc_status, **kwargs):
        return self._perform_inr_calcluation_steps(calc_status, exit_after_step='Finding T100', *(kwargs))


    def _perform_steps_1a_to_4a(self, calc_status, **kwargs):
        return self._perform_inr_calcluation_steps(calc_status, exit_after_step='Finding TClot', *(kwargs))


    def verify_calculations(self,
                            clotTime_only=False,
                            expect_spike=False,
                            average=False,
                            point_one_stdd=None,
                            point_two_stdd=None,
                            threshold_stdd=None,
                            point_two_slope=None,
                            threshold_slope=None,
                            verify_changes=False):

        # Take spectro readings from buffer and create .csv file
        # Import data from the .csv file and calculate clot time and INR value

        #0) Print out and parse audit log file for values from UUT

        calc_status = self.parse_audit_log_file(expect_spike)

        # 1-a) Gets the spectra readings from the buffer and returns data as a list of lists
        #   b) Creates spdg.csv file from the spectra data that can be analysed

        # 2-a) Extract useful data for INR calculations
        #   b) Average over useful data

        # 3-a) Calculate TS from the average spectro data
        #   b) Calculate T0 from the average spectro data
        #   c) Calculate  T100 from average spectro data
        #   d) Calculate  TFinish from average spectro data

        # 4-a} Calculate Clot Time
        #   b} Verify Spike Status
        #   c} Check if Clot Time is calculated correctly

        # 5  } Check if HCT value is calibrated correctly by using HCT LUT

        # 6  ) Check if sample applied matches HCT value

        # 7-a) Calculate uncompensated INR value by using INR LUT
        #   b) Calculate compensation factor
        #   c) Calculate INR value and check if INR value is calculated correctly

        # Verifying INR Algorithm Changes
        calc_status, _ =  self._perform_inr_calcluation_steps(calc_status, verify_TFinish=False,
                                                              clotTime_only=clotTime_only,
                                                              expect_spike=expect_spike, average=average,
                                                              point_one_stdd=point_one_stdd, point_two_stdd=point_two_stdd,
                                                              threshold_stdd=threshold_stdd, point_two_slope=point_two_slope,
                                                              threshold_slope=threshold_slope, verify_changes=verify_changes)

        return calc_status


    def verify_T100_not_found(self):

        # Take spectro readings from buffer and create .csv file
        # Import data from the .csv file and calculate clot time and INR value

        calc_status = self.parse_audit_log_file()

        # 1-a) Gets the spectra readings from the buffer and returns data as a list of lists
        # 1-b) Creates spdg.csv file from the spectra data that can be analysed
        # 2-a) Extract useful data for INR calculations
        # 2-b) Average over useful data
        # 3-a) Calculate TS from the average spectro data
        # 3-b) Calculate T0 from the average spectro data
        # 3-c) Calculate  T100 from average spectro data
        calc_status, spectro_data_average = self._perform_steps_1a_to_3c(calc_status)

        if not calc_status:
            try:
                calc_status = self._check_T100_not_found(spectro_data_average)

            except Exception as e:
                self.logging.exception(e)
                self.logging.info('Failed to record up to 1700 scans after T100 not found')
                calc_status = False
        else:
            calc_status = False
            self.logging.info('ERROR: T100 was found')

        return calc_status


    def verify_TS(self):

        # Take spectro readings from buffer and create .csv file
        # Import data from the .csv file and calculate clot time and INR value

        #0) Print out and parse audit log file for values from UUT
        calc_status = self.parse_audit_log_file()

        #1-a) Spectra readings, when succesful creates spdg.pkl file
        #   b) Extract spdg.pkl content and create spdg.csv that can be used for calculations
        # 2-a) Extract useful data for INR calculations
        #   b) Average over useful data
        # 3-a) Calculate TS from the average spectro data
        calc_status, _ = self._perform_steps_1a_to_3a(calc_status)

        if calc_status:
            if self.ICR.TS_index == self.UUT.TS_index:
                # Verify that TS was not found in the first 5 scans
                if ((int(self.ICR.TS_index) >= 10) and (int(self.UUT.TS_index) >= 10)):
                    calc_status = True
                else:
                    calc_status = False
                    self.logging.info('TS found in the first 11 scans')
            else:
                calc_status = False
                self.logging.info('ICR/UUT TS_Index mismatch')

        return calc_status


    def verify_T17000(self, clotTime_only=False, expect_spike=False):

        # Take spectro readings from buffer and create .csv file
        # Import data from the .csv file and calculate clot time and INR value
        calc_status = self.parse_audit_log_file(expect_spike)

        #1-a) Spectra readings, when succesful creates spdg.pkl file
        #   b) Extract spdg.pkl content and create spdg.csv that can be used for calculations

        # 2-a) Extract useful data for INR calculations
        #   b) Average over useful data

        # 3-a) Calculate TS from the average spectro data
        #   b) Calculate T0 from the average spectro data
        #   c) Calculate  T100 from average spectro data
        #   d) Calculate  TFinish from average spectro data
        #   e) Check TFinish

        # 4-a} Calculate Clot Time
        #   b} Verify Spike Status
        #   c} Check if Clot Time is calculated correctly

        # 6  ) Check if sample applied matches HCT value

        # 7-a) Calculate uncompensated INR value
        #   b) Calculate compensation factor
        #   c) Calculate INR value and check if INR value is calculated correctly
        calc_status, _ = self._perform_inr_calcluation_steps(calc_status,
                                                             clotTime_only=clotTime_only,
                                                             expect_spike=expect_spike,
                                                             calibrate_hct=False,
                                                             verify_changes=False,
                                                             verify_TFinish=True)

        return calc_status
