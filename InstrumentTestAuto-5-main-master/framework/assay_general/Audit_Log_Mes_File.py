'''
Created on 23 Aug 2018

@author: NHO
'''
from __future__ import absolute_import
import re
import ctypes
from framework.test.test import BaseTestCase

class AuditLogFile(object):
    '''
    This class:
    - fetches the file data
    - extracts the data from the output serial data
    '''
    
    def __init__(self, pathname, test_seq_number):
        self.wait_for_serial_output = BaseTestCase.wait_for_serial_output
        self.logging = BaseTestCase.logging
        self.sleep = BaseTestCase.sleep
        
        self.audit_log_data = ""
        
        fileNo = ctypes.c_long(test_seq_number).value
        fileName = "{}/{:08d}.MES".format(pathname,fileNo)
        self.logging.info("Fetching {}".format(fileName))
        
        waitfor = "TYPE:file, STATUS:OK_STATUS, PAYLOAD:{}"
        listCmd = "file dir {}".format(pathname)
        printCmd = "file print {}".format(fileName)
        
        _ignored = self.wait_for_serial_output(waitfor, wrapped_command=listCmd)
        self.sleep(0.2)
        serOut = self.wait_for_serial_output(waitfor, wrapped_command=printCmd, verbose=False)
        
        if not serOut:
            self.logging.error("AuditLogFile.__init__ :: ERROR: Failed to read Measurement file from Target!")
        else:
            serLines = serOut.replace("\r", "").split("\n")
            first=None # inclusive
            last=None  # non-inclusive
            
            for lineNo, line in enumerate(serLines):
                if line.startswith("Tag:") and (first is None):
                    first = lineNo
                    self.logging.info("First line found at index {}".format(first))
                
                if (waitfor in line) and (first is not None):
                    last = lineNo
                    self.logging.info("Last line found at index {}".format(last))
                                
            if (first is not None) and (last is not None):
                self.audit_log_data = serLines[first:last]
                
        
        self.logging.info("Audit_Log_Data read was: ++++ \n{}\n ++++ ".format("\n".join(self.audit_log_data)))
        

    def _extract_assay_compensation_params_details(self):
        start_of_compensation = "      HCT Compensation params"
        assay_index = "assayIndex"
        threshold_1 = "Threshold 1  (low)"
        threshold_2 = "Threshold 2  (high)"
        compensationSlope_low = "CompensationRegionSlope (low)"
        compensationSlope_mid = "CompensationRegionSlope (mid)"
        compensationSlope_high = "CompensationRegionSlope (high)"

        compensation_params_details = []
        
        data = iter(self.audit_log_data)
        
        try:
            while True:
                line = next(data)
                m = re.search(start_of_compensation, line)
                
                if m:
                    assay_cal_details = {"assay_number":0,
                                         "threshold_1":0.0,
                                         "threshold_2":0.0,
                                         "compensationSlope_low":0.0,
                                         "compensationSlope_mid":0.0,
                                         "compensationSlope_high":0.0,
                                         "end_of_block":""}
                    line = next(data)
                    
                    while assay_cal_details["end_of_block"] == "":
                        line = next(data) # This is a divider line
                        line = line.strip()
                            
                        if line.startswith(assay_index):
                            assay_data = line.strip().split("=")
                            assay_cal_details["assay_index"] = str(assay_data[1])
                        
                        if line.startswith(threshold_1):
                            assay_data = line.strip().split("=")
                            assay_cal_details["threshold_1"] = float(assay_data[1])
                        
                        elif line.startswith(threshold_2):
                            assay_data = line.strip().split("=")
                            assay_cal_details["threshold_2"] = float(assay_data[1])
                        
                        elif line.startswith(compensationSlope_low):
                            assay_data = line.strip().split("=")
                            assay_cal_details["compensationSlope_low"] = float(assay_data[1])
                            
                        elif line.startswith(compensationSlope_mid):
                            assay_data = line.strip().split("=")
                            assay_cal_details["compensationSlope_mid"] = float(assay_data[1])
                            
                        elif line.startswith(compensationSlope_high):
                            assay_data = line.strip().split("=")
                            assay_cal_details["compensationSlope_high"] = float(assay_data[1])
                            
                        elif line == "-"*len(line): # first divider
                            assay_cal_details["end_of_block"] = line.strip()
                    
                    compensation_params_details.append(assay_cal_details)
        
        except StopIteration:
            #End of the data
            pass
        
        return compensation_params_details
    
    
    def _extract_assay_compensation_results(self):
        start_cal_curve = r"Assay Number (\d+) : (\w+) (\w+) Compensation"
        factor_applied = r"Factor applied = (\d+.\d*)"
        uncompensated_val = r"Uncompensated = (\d+.\d*)"
        compensated_val = r"Compensated value = (\d+.\d*)"
        
        compensated_results = []
        
        data = iter(self.audit_log_data)
        
        try:
            while True:
                line = next(data)
                m = re.search(start_cal_curve, line)
                
                if m:
                    assay_comp_details = {"assay_number":m.group(1),
                                         "factor_applied":0.0,
                                         "uncompensated_val":0.0,
                                         "compensated_val":0.0}
                    
                    while assay_comp_details["compensated_val"] == 0.0:
                        line = next(data)
                        line = line.strip()
                        
                        if line.startswith('Factor'):
                            m = re.search(factor_applied, line)
                            if m:
                                assay_comp_details["factor_applied"] = float(m.group(1))
                        
                        elif line.startswith('Uncompensated'):
                            m = re.search(uncompensated_val, line)
                            if m:
                                assay_comp_details["uncompensated_val"] = float(m.group(1))
                        
                        elif line.startswith('Compensated'):
                            m = re.search(compensated_val, line)
                            if m:
                                assay_comp_details["compensated_val"] = float(m.group(1))
                        
                    compensated_results.append(assay_comp_details)
        
        except StopIteration:
            #End of the data
            pass
        
        return compensated_results
    
    
    def _extract_assay_calibration_curve_details(self):
        start_cal_curve = r"Assay Number (\d+) : Applying Calibration Curve"
        assay_data_type = r"DataType   : "
        assay_sample_type = r"SampleType : "
        assay_value_in_out = r"ValueIn = (\d+.\d*) -> ValueOut = (\d+.\d*)"
        calibration_curve_details = []
        
        data = iter(self.audit_log_data)
        
        try:
            while True:
                line = next(data)
                m = re.search(start_cal_curve, line)
                
                if m:
                    assay_cal_details = {"assay_number":m.group(1), "data_type":"",
                                         "sample_type":"",
                                         "value_in":0.0, "value_out":0.0,
                                         "description":""}
                    
                    while assay_cal_details["description"] == "":
                        line = next(data)
                        line = line.strip()
                        
                        if line.startswith(assay_data_type):
                            assay_data = line[len(assay_data_type):].strip()
                            assay_cal_details["data_type"] = assay_data.split(", ")[0]
                        
                        elif line.startswith(assay_sample_type):
                            assay_data = line[len(assay_sample_type):].strip()
                            assay_cal_details["sample_type"] = assay_data
                        
                        elif line.startswith("ValueIn"):
                            m = re.search(assay_value_in_out, line)
                            if m:
                                assay_cal_details["value_in"] = float(m.group(1))
                                assay_cal_details["value_out"] = float(m.group(2))
                        
                        elif line == "-"*len(line): # first divider
                            line = next(data) # blank line
                            line = next(data) # second divider
                            line = next(data) # description
                            assay_cal_details["description"] = line.strip()
                    
                    calibration_curve_details.append(assay_cal_details)
        
        except StopIteration:
            #End of the data
            pass
        
        return calibration_curve_details
    
    
    def _extract_assay_cal_curve_LUT(self):
        start_cal_curve = r"Assay Number (\d+)"
        num_of_lookup_points = "numberLookUpPoints"
        conv_factor = "convFactor "
        zero_point_start = "0:"
        one_point_start = "1:"
        two_point_start = "2:"
        x_and_y_values = r"x= +(\d+(\.\d*)?), y\(int\)= +(\d+(\.\d*)?)"
        
        cal_curve_details = []
        
        data = iter(self.audit_log_data)
        
        try:
            while True:
                line = next(data)
                m = re.search(start_cal_curve, line)
                
                if m:
                    assay_cal_details = {"assay_number":m.group(1),
                                         "num_lookup_points":0,
                                         "conv_factor":0.0,
                                         "x_0":0, "y_0":0,
                                         "x_1":0, "y_1":0,
                                         "x_2":0, "y_2":0}
                    while assay_cal_details["y_1"] == 0:
                        line = next(data)
                        line = line.strip()
                        if num_of_lookup_points in line:
                            lookup_points = line.split(':')[1]
                            assay_cal_details["num_lookup_points"] = int(lookup_points)
                            
                        elif conv_factor in line:
                            factor = line.split(':')[1]
                            assay_cal_details["conv_factor"] = float(factor)
                            
                        elif zero_point_start in line:
                            m = re.search(x_and_y_values, line)
                            if m:
                                assay_cal_details["x_0"] = int(m.group(1))
                                assay_cal_details["y_0"] = int(m.group(3))
                                
                        elif one_point_start in line:
                            m = re.search(x_and_y_values, line)
                            if m:
                                assay_cal_details["x_1"] = int(m.group(1))
                                assay_cal_details["y_1"] = int(m.group(3))
                                
                            if assay_cal_details["num_lookup_points"] == 3:
                                line = next(data)
                                line = line.strip()
                                if two_point_start in line:
                                    m = re.search(x_and_y_values, line)
                                    if m:
                                        assay_cal_details["x_2"] = int(m.group(1))
                                        assay_cal_details["y_2"] = int(m.group(3))
                            
                            
                    cal_curve_details.append(assay_cal_details)
        
        except StopIteration:
            #End of the data
            pass
        
        return cal_curve_details
    

    def _extract_any_assay_cal_curve_LUT(self, SAMPLE_TYPE):
        start_assay_block = r"Assay Number (\d+)"
        start_cal_curve = "Cal Curve Index"
        num_of_lookup_points = "numberLookUpPoints"
        conv_factor = "convFactor "
        look_for = "x"
        x_value = 0
        y_value = 0
        x_and_y_values = r"x= +(\d+(\.\d*)?), y\(int\)= +(\d+(\.\d*)?)"
        
        cal_curve_details = []
        
        data = iter(self.audit_log_data)
        
        try:
            while True:
                cal_curve_found = False
                line = next(data)
                m = re.search(start_assay_block, line)
                if m:
                    assay_cal_details = {"assay_number":m.group(1),
                                         "sample_type":"",
                                         "num_lookup_points":2,
                                         "conv_factor":0.0,
                                         "cal_curve":[]}
                    while not cal_curve_found:
                        line = next(data)
                        m = re.search(start_cal_curve, line)
                        if m:
                            while assay_cal_details["sample_type"] == "":
                                line = next(data)
                                line = line.strip()
                                if SAMPLE_TYPE in line:
                                    assay_cal_details["sample_type"] = SAMPLE_TYPE
                            
                            while len(assay_cal_details["cal_curve"]) != assay_cal_details["num_lookup_points"]:
                                line = next(data)
                                line = line.strip()
                                if num_of_lookup_points in line:
                                    lookup_points = line.split(':')[1]
                                    assay_cal_details["num_lookup_points"] = int(lookup_points)
                            
                                elif conv_factor in line:
                                    factor = line.split(':')[1]
                                    assay_cal_details["conv_factor"] = float(factor)
                            
                                elif look_for in line:
                                    cal_values = []
                                    m = re.search(x_and_y_values, line)
                                    if m:
                                        x_value = int(m.group(1))
                                        y_value = int(m.group(3))
                                        cal_values = [x_value, y_value]
                                        assay_cal_details["cal_curve"].append(cal_values)
                            
                            cal_curve_details.append(assay_cal_details)
                            cal_curve_found = True
        
        except StopIteration:
            #End of the data
            pass
        
        return cal_curve_details
    
    
    def sample_type(self):
        ''' Read the sample type from the Audit Log Measurement file
        ''' 
        calibration_curve_details = self._extract_assay_calibration_curve_details()
        
        sample_type = ""
        
        for assay in calibration_curve_details:
            if (("OPT_HAEMATOCRIT" in assay["data_type"]) and
                ("HCT" in assay["description"])):
                sample_type = assay["sample_type"]
        
        return sample_type
    
    
    def clot_time_raw_value(self):
        ''' Read the raw clot_time value from the Audit Log Measurement file
        '''
        calibration_curve_details = self._extract_assay_calibration_curve_details()
        
        clot_time = 0.0
        
        for assay in calibration_curve_details:
            if (("TIME" in assay["data_type"]) and
                ("INR" in assay["description"])):
                clot_time = assay["value_in"]
        
        return clot_time
    
    
    def hct_percent_raw_value(self):
        ''' Read the raw HCT Percent value from the Audit Log Measurement file
        ''' 
        calibration_curve_details = self._extract_assay_calibration_curve_details()
        
        hct_percent = 0.0
        
        for assay in calibration_curve_details:
            if (("OPT_HAEMATOCRIT" in assay["data_type"]) and
                ("HCT" in assay["description"])):
                hct_percent = assay["value_in"]
        
        return hct_percent
    
    
    def hct_percent_value(self):
        ''' Read the HCT Percent value from the Audit Log Measurement file
        ''' 
        calibration_curve_details = self._extract_assay_calibration_curve_details()
        
        hct_percent = 0.0
        
        for assay in calibration_curve_details:
            if (("OPT_HAEMATOCRIT" in assay["data_type"]) and
                ("HCT" in assay["description"])):
                hct_percent = assay["value_out"]
        
        return hct_percent
    
    
    def raw_optical_signal_value(self, assay_nr):
        ''' Read the Raw Optical Signal value from the Audit Log Measurement file
        ''' 
        calibration_curve_details = self._extract_assay_calibration_curve_details()
        
        raw_optical_signal = 0.0
        
        for assay in calibration_curve_details:
            if (("FLUORESCENCE" in assay["data_type"]) and
                (str(assay_nr) in assay["assay_number"])):
                raw_optical_signal = assay["value_in"]
        
        return raw_optical_signal
    
    
    def optical_signal_value(self, assay_nr):
        ''' Read the calibrated Optical Signal value from the Audit Log Measurement file
        ''' 
        calibration_curve_details = self._extract_assay_calibration_curve_details()
        
        optical_signal = 0.0
        
        for assay in calibration_curve_details:
            if (("FLUORESCENCE" in assay["data_type"]) and 
                (str(assay_nr) in assay["assay_number"])):
                optical_signal = assay["value_out"]
        
        return optical_signal
    

    def get_int(self, the_string):
        '''
        @function get_int
        @param[in] the_string - the search word being looked for
        @return int(value) - the value belonging to the string
        '''  
        data = iter(self.audit_log_data)
        
        try:
            while True:
                line = next(data)
                if the_string in line:
                    line = line[len(the_string):].strip()
                    value = re.search(r'-?\d+', line).group()
                    break
        except StopIteration:
            #End of the data
            pass
        
        return int(value)
    
    
    def get_float(self, the_string):
        '''
        @function get_float
        @param[in] the_string - the search word being looked for
        @return float(value) - the value belonging to the search word
        '''  
        data = iter(self.audit_log_data)
        
        try:
            while True:
                line = next(data)
                if the_string in line:
                    line = line[len(the_string):].strip()
                    value = re.search(r'-?\d+.\d*', line).group()
                    break  
        except StopIteration:
            #End of the data
            pass
        
        return float(value)
      
    
    def get_string(self, the_string):
        '''
        @function get_string
        @param[in] the_string - the search word being looked for
        @return string(value) - the value belonging to the search word
        '''
        data = iter(self.audit_log_data)
        
        try:
            while True:
                line = next(data)
                if the_string in line:
                    value = line[len(the_string):].strip() 
        except StopIteration:
            #End of the data
            pass
        
        return value
     
    
    def get_HCT_LUT(self):
        '''
        @function get_HCT_LUT
        @return array - the calibration curve parameters for HCT
        ''' 
        cal_curve_details = self._extract_assay_cal_curve_LUT()
        
        conv_factor = 0.0
        x_0 = 0
        y_int_0 = 0
        x_1 = 0
        y_int_1 = 0
        
        for assay in cal_curve_details:
            if ("1" in assay["assay_number"]):
                conv_factor = assay["conv_factor"]
                x_0 = assay["x_0"]
                y_int_0 = assay["y_0"]
                x_1 = assay["x_1"]
                y_int_1 = assay["y_1"]
        
        return [conv_factor, x_0, y_int_0, x_1, y_int_1]
    
    
    def get_INR_LUT(self):
        '''
        @function get_INR_LUT
        @return array - the calibration curve parameters for INR
        '''  
        cal_curve_details = self._extract_assay_cal_curve_LUT()
        
        conv_factor = 0.0
        x_0 = 0
        y_int_0 = 0
        x_1 = 0
        y_int_1 = 0
        
        for assay in cal_curve_details:
            if ("2" in assay["assay_number"]):
                conv_factor = assay["conv_factor"]
                x_0 = assay["x_0"]
                y_int_0 = assay["y_0"]
                x_1 = assay["x_1"]
                y_int_1 = assay["y_1"]
        
        return [conv_factor, x_0, y_int_0, x_1, y_int_1]
    
    
    def get_assay_LUT(self, assay_nr, SAMPLE_TYPE):
        '''
        @function get_assay_LUT
        @return array - the calibration curve parameters for any assay
        '''
        cal_curve_details = self._extract_any_assay_cal_curve_LUT(SAMPLE_TYPE)
        
        conv_factor = 0.0
        cal_curve_params = []
        
        for assay in cal_curve_details:
            if (str(assay_nr) in assay["assay_number"]):
                conv_factor = assay["conv_factor"]
                cal_curve_params = assay["cal_curve"]
                    
        return [conv_factor, cal_curve_params]
    
    
    def get_assay_compensation_params(self, assay_nr):
        compensation_params_details = self._extract_assay_compensation_params_details()
        
        threshold_1 = 0.0
        threshold_2 = 0.0
        compensationSlope_low = 0.0
        compensationSlope_mid = 0.0
        compensationSlope_high = 0.0
        
        for assay in compensation_params_details:
            if (str(assay_nr) in assay["assay_index"]):
                threshold_1 = assay["threshold_1"]
                threshold_2 = assay["threshold_2"]
                compensationSlope_low = assay["compensationSlope_low"]
                compensationSlope_mid = assay["compensationSlope_mid"]
                compensationSlope_high = assay["compensationSlope_high"]
        
        return [threshold_1, threshold_2, compensationSlope_low, compensationSlope_mid, compensationSlope_high]
    
    
    def get_assay_compensation_results(self, assay_nr):
        compensation_results = self._extract_assay_compensation_results()
        
        factor_applied = 0.0
        uncompensated_val = 0.0
        compensated_val = 0.0
        
        for assay in compensation_results:
            if (str(assay_nr) in assay["assay_number"]):
                factor_applied = assay["factor_applied"]
                uncompensated_val = assay["uncompensated_val"]
                compensated_val = assay["compensated_val"]
        
        return [factor_applied, uncompensated_val, compensated_val]
