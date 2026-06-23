''' 
this is used to hold and print the INR test results as they are collected
'''
class linear_regression:
    def __init__(self,slope, intercept, rvalue, pvalue, stderror):
        self.slope = slope
        self.intercept = intercept
        self.rvalue = rvalue
        self.pvalue = pvalue
        self.stderror = stderror
        
class compensation_params:
    def __init__(self, threshold_low, threshold_high, compensation_slope_low, compensation_slope_mid, compensation_slope_high, INR_cal_values, HCT_cal_values):
        self.threshold_low = threshold_low
        self.threshold_high = threshold_high
        self.compensation_slope_low = compensation_slope_low
        self.compensation_slope_mid = compensation_slope_mid
        self.compensation_slope_high = compensation_slope_high
        self.INR_cal_values = INR_cal_values
        self.HCT_cal_values = HCT_cal_values
        
class inr_results():
    def __init__(self, resultsName):
        self.clot_time_value = None
        self.clot_time_unit = None
        self.HCT_raw_value = None
        self.HCT_value = None
        self.HCT_unit = None
        self.HCT_compensation_factor_value = None
        self.sample_type = None
        self.max_threshold = None
        self.blood_threshold = None
        self.plasma_threshold = None
        self.INR_uncompensated_value = None
        self.INR_value = None
        self.INR_tolerance = None
        self.TS_index = None
        self.TS_amplitude = None
        self.T0_index = None
        self.T0_amplitude = None
        self.T100_index = None
        self.T100_amplitude = None
        self.TFinish_index = None
        self.TFinish_amplitude = None
        self.TClot_index = None
        self.TClot_amplitude = None
        self.regression_start_percent = None
        self.regression_end_percent = None
        self.intercept = None
        self.slope = None
        self.results_Name = resultsName
        self.centre_wavelength_index = None
        self.centre_wavelength = None
        self.combination_method = None
        self.half_bin_width = None
        self.moving_average_length = None
        self.sample_interval_second = None
        self.clot_number_samples = None
        self.clot_threshold_amplitude = None
        self.minimum_drop_amplitude = None
        self.T100_rise_amplitude = None
        self.final_rise_amplitude = None
        self.regression_start_index = None
        self.regression_end_index = None
        self.regression_half_index = None
        self.moving_average_amplitude = None
        self.moving_average_amplitude_previous = None
        self.pre_clot_average = None
