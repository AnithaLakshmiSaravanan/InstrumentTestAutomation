'''
Created on 23 Aug 2018

@author: NHO
'''
from __future__ import absolute_import
import re
from datetime import datetime
from itertools import dropwhile

from framework.assay_general.Serial_Output import SerialOutput
from framework.test.test import BaseTestCase


class LotFileFromDevice(SerialOutput):
    '''
        This class extends the cleaned serial output from the "file lfprint"
        command and makes the various fields and data from the LOT file
        available for query.
    '''

    def __init__(self):
        super(LotFileFromDevice, self).__init__("")
        self.lf_data = []

    def read_lot_file(self, wrapped_command="file lfprint"):
        """

        :param wrapped_command: Allows for a different wrapped command, e.g. lfopen rather than lfprint.
        :return:
        """

        BaseTestCase.wait_for_serial_output("STATUS:OK_STATUS",
                                            timeout=5,
                                            wrapped_command="file ENABLE_LOT_DEBUG_PRINT 1")

        lot_file_data = BaseTestCase.wait_for_serial_output("STATUS:OK_STATUS",
                                                            timeout=5,
                                                            wrapped_command=wrapped_command)

        BaseTestCase.wait_for_serial_output("STATUS:OK_STATUS",
                                            timeout=5,
                                            wrapped_command="file ENABLE_LOT_DEBUG_PRINT 0")

        if lot_file_data:
            self.serial_string = self.clean_serial_output(lot_file_data)
            self.lf_data = self.serial_string.split("\n")

    def _find_regex_in_data(self, re_pattern_string):
        re_pattern = re.compile(re_pattern_string)
        for line in self.lf_data:
            m = re_pattern.match(line)
            if m:
                return m

        # No Match
        return False

    def _find_multiple_regex_in_data(self, re_pattern_string):
        re_list = []
        re_pattern = re.compile(re_pattern_string)
        for line in self.lf_data:
            m = re_pattern.match(line)
            if m:
                re_list.append(m)

        # No Match
        return re_list

    @property
    def total_number_of_measurements_required(self):
        m = self._find_regex_in_data(r".*numberResultsBlocks\s+?(\d+).*")
        if m:
            return int(m.group(1))

        # No Match
        return 0

    @property
    def device_lot_number(self):
        m = self._find_regex_in_data(r".*lotNumber:\s+?(\d+).*")
        if m:
            return int(m.group(1))

        # No Match
        return 0

    @property
    def tst_type_number(self):
        m = self._find_regex_in_data(r".*testTypeNumber\s+?(\d+)\s+(.*)")
        if m:
            return int(m.group(1))

        # No Match
        return 0

    @property
    def tst_type_name(self):
        m = self._find_regex_in_data(r".*testTypeNumber\s+?(\d+)\s+(.*)")
        if m:
            return m.group(2).strip()

        # No Match
        return ""

    @property
    def tst_strip_name(self):
        m = self._find_regex_in_data(r".*testStripName:\s+?(\S.*)")
        if m:
            return m.group(1).strip()

        # No Match
        return ""

    @property
    def expiry_date(self):
        m = self._find_regex_in_data(r".*expiryDate:\s+?(\d+)/(\d+)/(\d+)\s+.*")
        if m:
            self.logging.debug("Found expiry date: {} / {} / {}".format(m.group(1), m.group(2), m.group(3)))
            day = int(m.group(1))
            month = int(m.group(2))
            year = int(m.group(3))
            return datetime(year, month, day, 23, 59, 59)

        # No Match
        return datetime(2000, 1, 1, 23, 59, 59)

    @property
    def assay_numbers(self):
        assayNumbers = []

        re_list = self._find_multiple_regex_in_data(r".*Assay Number\s+?(\d+)\s*")
        for m in re_list:
            assayNumbers.append(int(m.group(1)))

        return assayNumbers

    @property
    def assay_indexes(self):
        assayIndexes = []

        re_list = self._find_multiple_regex_in_data(r".*assayIndex\s+:(\d+)\s*")
        for m in re_list:
            assayIndexes.append(int(m.group(1)))

        return assayIndexes

    @property
    def assay_type_numbers(self):
        assayTypeNumbers = []

        re_list = self._find_multiple_regex_in_data(r".*assayTypeNumber\s+:(\d+)\s*")
        for m in re_list:
            assayTypeNumbers.append(int(m.group(1)))

        return assayTypeNumbers

    @property
    def assay_result_index_vs_identification_numbers(self):
        result_index_vs_identification_numbers = {}
        for m in re.finditer(r'resultIndex:(\d+)\n.*\n.*assayIdentificationNumber:(\d+)\n', self.serial_string):
            # add to dictionary
            result_index_vs_identification_numbers[m.group(1)] = int((m.group(2)))

        # if dictionary not empty
        if result_index_vs_identification_numbers:
            return result_index_vs_identification_numbers
        else:
            # no Matches
            return False

    @property
    def assay_result_index_vs_names(self):
        result_index_vs_names = {}
        for m in re.finditer(r'resultIndex:(\d+)\n.*name:(.*)\n', self.serial_string):
            # add to dictionary
            result_index_vs_names[m.group(1)] = m.group(2)

        # if dictionary not empty
        if result_index_vs_names:
            return result_index_vs_names
        else:
            # no Matches
            return False

    @property
    def conversion_factors(self):
        convFactors = []

        re_list = self._find_multiple_regex_in_data(r".*convFactor\s+:\s*([\-\.0-9]+)\s*")
        for m in re_list:
            try:
                convFactors.append(float(m.group(1).strip()))
            except ValueError:
                self.logging.warning("Non-numeric conversion factor found: {}".format(m.group(1)))
                convFactors.append(0.0)

        return convFactors

    @property
    def data_types(self):
        dataTypes = []

        re_list = self._find_multiple_regex_in_data(r".*dataType\s+:(\S.*)")
        for m in re_list:
            dataTypes.append(m.group(1).strip())

        return dataTypes

    @property
    def sample_types(self):
        sample_types_list = []
        re_pattern = re.compile(r".*SampleTypes:\s*")

        data = iter(self.lf_data)

        try:
            while True:
                end_of_sample_types_list = False
                line = next(data)
                m = re_pattern.match(line)
                if m:
                    while not end_of_sample_types_list:
                        line = next(data)
                        line = line.strip()
                        if '---' in line:
                            end_of_sample_types_list = True
                            return sample_types_list
                        sample_types_list.append(line)

        except StopIteration:
            #End of the data
            pass

        # No Match
        return sample_types_list

    @property
    def extract_assay_cal_curve(self):
        start_cal_curve = r"Assay Number (\d+)"
        conv_factor = "convFactor "
        zero_val_start = "0:"
        ones_val_start = "1:"
        x_and_y_values = r"x= +(\d+(\.\d*)?), y\(int\)= +(\d+(\.\d*)?)"

        cal_curve_details = []

        data = iter(self.lf_data)

        try:
            while True:
                line = next(data)
                m = re.search(start_cal_curve, line)

                if m:
                    assay_cal_details = {"assay_number": m.group(1),
                                         "conv_factor": 0.0,
                                         "x_0": 0, "y_0": 0,
                                         "x_1": 0, "y_1": 0}
                    while assay_cal_details["y_1"] == 0:
                        line = next(data)
                        line = line.strip()
                        if conv_factor in line:
                            convFactor = line.split(':')[1]
                            assay_cal_details["conv_factor"] = float(convFactor)

                        elif zero_val_start in line:
                            m = re.search(x_and_y_values, line)
                            if m:
                                assay_cal_details["x_0"] = int(m.group(1))
                                assay_cal_details["y_0"] = int(m.group(3))

                        elif ones_val_start in line:
                            m = re.search(x_and_y_values, line)
                            if m:
                                assay_cal_details["x_1"] = int(m.group(1))
                                assay_cal_details["y_1"] = int(m.group(3))

                    cal_curve_details.append(assay_cal_details)

        except StopIteration:
            #End of the data
            pass

        return cal_curve_details

    def get_assay_LUT(self, assay_nr):
        cal_curve_details = self.extract_assay_cal_curve

        conv_factor = 0.0
        x_0 = 0
        y_int_0 = 0
        x_1 = 0
        y_int_1 = 0

        for assay in cal_curve_details:
            if (assay_nr in assay["assay_number"]):
                conv_factor = assay["conv_factor"]
                x_0 = assay["x_0"]
                y_int_0 = assay["y_0"]
                x_1 = assay["x_1"]
                y_int_1 = assay["y_1"]

        return [conv_factor, x_0, y_int_0, x_1, y_int_1]

    @property
    def hct_calculation_params(self):
        hct_calc_params = {}

        capture_group_for_identifier = "identifer"
        capture_group_for_val = "param_val"

        re_list = self._find_multiple_regex_in_data(
            r".*(?P<identifer>(plasmaMaxThreshValue|bloodThreshValue|bloodMaxValue))\s*=\s*(?P<param_val>([\-\.0-9]+))\s*")
        for m in re_list:
            try:
                hct_calc_params[m.group(capture_group_for_identifier)] = (float(m.group(capture_group_for_val)))
            except ValueError:
                self.logging.warning("Non-numeric conversion factor found: {}".format(m.group(capture_group_for_val)))

        return hct_calc_params

    @property
    def get_quantitative_thresholding_values(self):
        # Start of section found
        match_pattern = '.*LOT_ID_QUANTITATIVE_RESULT_PARAMS_THRESHOLDING.*'
        result_index_str = r"resultIndex:(\d+)"
        range_tresh_str = "rangeThresh"
        max_diff_high_str = "maxDifferenceHighAssays"
        max_diff_range_str = "maxDifferenceRange"
        displayable_str = "displayable"

        thresh_block_details = []

        data = iter(self.lf_data)
        count = 0

        try:
            while True:
                line = next(data)
                match = re.search(match_pattern, line)
                if match:
                    line = next(data)
                    line = line.strip()
                    m = re.search(result_index_str, line)
                    if m:
                        num = count + 1
                        result_thresh_values = {"result_index": m.group(1),
                                                "range_thresh": 0.0,
                                                "max_diff_high": 0.0,
                                                "max_diff_range": 0.0,
                                                "displayable": num}
                        while result_thresh_values["displayable"] == num:
                            line = next(data)
                            line = line.strip()
                            if range_tresh_str in line:
                                val = line.split(':')[2]
                                result_thresh_values["range_thresh"] = float(val)
                            if max_diff_high_str in line:
                                val = line.split(':')[2]
                                result_thresh_values["max_diff_high"] = float(val)
                            if max_diff_range_str in line:
                                val = line.split(':')[2]
                                result_thresh_values["max_diff_range"] = float(val)
                            if displayable_str in line:
                                val = line.split(':')[2]
                                result_thresh_values["displayable"] = int(val)

                        thresh_block_details.append(result_thresh_values)
                        count += 1

        except StopIteration:
            #End of the data
            pass

        return thresh_block_details

    @property
    def get_thresholding_percentage_values(self):
        # Start of section found
        match_pattern = ".*LOT_ID_QUALITATIVE_RESULT_PARAMS_THRESHOLDING_PERCENTAGE_CHECK.*"
        result_index_str = r"resultIndex:(\d+)"
        range_tresh_str = "rangeThresh"
        max_percentage_diff_high_str = "maxPercentageDifferenceHighAssays"
        max_absolue_diff_high_str = "maxAbsoluteDifferenceHighAssays"
        switchover_high_str = "percentageAbsoluteSwitchoverHighAssays"
        max_percentage_diff_range_str = "maxPercentageDifferenceRange"
        max_absolute_diff_range_str = "maxAbsoluteDifferenceRangeAssays"
        switchover_range_str = "percentageAbsoluteSwitchoverRangeAssays"
        displayable_str = "displayable"
        struct_length = "structLength"

        thresh_block_details = []

        data = iter(self.lf_data)

        try:
            while True:
                line = next(data)
                match = re.search(match_pattern, line)
                if match:
                    line = next(data)
                    line = line.strip()
                    m = re.search(result_index_str, line)
                    if m:
                        result_thresh_values = {"result_index": m.group(1),
                                                "range_thresh": 0.0,
                                                "max_percentage_diff_high": 0.0,
                                                "max_absolute_diff_high": 0.0,
                                                "switchover_high": 0.0,
                                                "max_percentage_diff_range": 0.0,
                                                "max_absolute_diff_range": 0.0,
                                                "switchover_range": 0.0,
                                                "displayable": 0,
                                                "struct_length": 0}
                        while result_thresh_values["struct_length"] == 0:
                            line = next(data)
                            line = line.strip()
                            if range_tresh_str in line:
                                val = line.split(':')[2]
                                result_thresh_values["range_thresh"] = float(val)
                            if max_percentage_diff_high_str in line:
                                val = line.split(':')[2]
                                result_thresh_values["max_percentage_diff_high"] = float(val)
                            if max_absolue_diff_high_str in line:
                                val = line.split(':')[2]
                                result_thresh_values["max_absolute_diff_high"] = float(val)
                            if switchover_high_str in line:
                                val = line.split(':')[2]
                                result_thresh_values["switchover_high"] = float(val)
                            if max_percentage_diff_range_str in line:
                                val = line.split(':')[2]
                                result_thresh_values["max_percentage_diff_range"] = float(val)
                            if max_absolute_diff_range_str in line:
                                val = line.split(':')[2]
                                result_thresh_values["max_absolute_diff_range"] = float(val)
                            if switchover_range_str in line:
                                val = line.split(':')[2]
                                result_thresh_values["switchover_range"] = float(val)
                            if displayable_str in line:
                                val = line.split(':')[2]
                                result_thresh_values["displayable"] = int(val)
                            if struct_length in line:
                                val = line.split(':')[2]
                                result_thresh_values["struct_length"] = int(val)

                        thresh_block_details.append(result_thresh_values)

        except StopIteration:
            #End of the data
            pass

        return thresh_block_details

    def get_result_thresh_block_high_values(self, result_index):
        thresh_block_details = self.get_thresholding_percentage_values

        range_thresh = 0.0
        max_percentage_diff_high = 0.0
        max_absolute_diff_high = 0.0
        switchover_high = 0.0

        for result in thresh_block_details:
            if (result_index in result["result_index"]):
                range_thresh = result["range_thresh"]
                max_percentage_diff_high = result["max_percentage_diff_high"]
                max_absolute_diff_high = result["max_absolute_diff_high"]
                switchover_high = result["switchover_high"]

        return [range_thresh, max_percentage_diff_high, max_absolute_diff_high, switchover_high]

    def get_result_thresh_block_range_values(self, result_index):
        thresh_block_details = self.get_thresholding_percentage_values

        range_thresh = 0.0
        max_percentage_diff_range = 0.0
        max_absolute_diff_range = 0.0
        switchover_range = 0.0

        for result in thresh_block_details:
            if (result_index in result["result_index"]):
                range_thresh = result["range_thresh"]
                max_percentage_diff_range = result["max_percentage_diff_range"]
                max_absolute_diff_range = result["max_absolute_diff_range"]
                switchover_range = result["switchover_range"]

        return [range_thresh, max_percentage_diff_range, max_absolute_diff_range, switchover_range]

    def get_result_quant_thresh_block_values(self, result_index):
        thresh_block_details = self.get_quantitative_thresholding_values

        range_thresh = 0.0
        max_diff_high = 0.0
        max_diff_range = 0.0

        for result in thresh_block_details:
            if (result_index in result["result_index"]):
                range_thresh = result["range_thresh"]
                max_diff_high = result["max_diff_high"]
                max_diff_range = result["max_diff_range"]

        return [range_thresh, max_diff_high, max_diff_range]

    @property
    def get_lot_id_assay_params(self):
        # Start of section found
        match_pattern = ".*LOT_ID_ASSAY_IDENTIFICATION_PARAMS.*"
        assay_index_str = r"assayIndex:(\d+)"
        assay_type_number_str = "assayTypeNumber"

        lot_id_assay_param = []

        data = iter(self.lf_data)

        try:
            while True:
                line = next(data)
                match = re.search(match_pattern, line)
                if match:
                    line = next(data)
                    line = line.strip()
                    m = re.search(assay_index_str, line)
                    if m:
                        id_assay_params = {"assay_index": m.group(1),
                                           "assay_type_number": 0}

                        while id_assay_params["assay_type_number"] == 0:
                            line = next(data)
                            line = line.strip()
                            if assay_type_number_str in line:
                                val = line.split(':')[2]
                                id_assay_params["assay_type_number"] = float(val)
                                self.logging.info('Val is:{}'.format(val))

                        lot_id_assay_param.append(id_assay_params)

        except StopIteration:
            #End of the data
            pass

        self.logging.info('Lot params: {}'.format(lot_id_assay_param))

        return lot_id_assay_param

    @property
    def get_quant_result_params(self):
        """
        Parse the (internally stored) Lot Cal File data for sections relating to
        LOT_ID_QUANTITATIVE_RESULT_PARAMS, and return a list of objects that can be
        dereferenced by key name.

        @return a list of dict objects - The units under result index specified
        
        e.g. [{'unit':'mg/L FEU', 'resultIndex':'2', ...} , {...} ]
        """
        all_sections = self.__get_LCF_sections_with_header("LOT_ID_QUANTITATIVE_RESULT_PARAMS")
        gathered_sections = []

        params_names = ["resultIndex",
                        "name",
                        "assayIdentificationNumber",
                        "units",
                        "significantFigures",
                        "decimals",
                        "maxAnalyticalUnits",
                        "minAnalyticalUnits",
                        "structLength",
                        ]

        for section in all_sections:
            section_data = {}

            for name in params_names:
                # Keys are for mandatory values - dereference '[0]' is expected to be safe here
                # Note: We systematically are getting the first instance of the value here
                section_data[name] = self.__get_value_from_LCF_section(section, name)[0]

            gathered_sections.append(section_data)

        return gathered_sections

    def __get_value_from_LCF_section(self, section_str, keyname):
        """ Given a section string, and a keyname,
        find all instances of keyname and obtain their values.

        Returns the values in the order they are encountered in the section string data.

        @param section_str : string repesenting a single LCF section block

        @param keyname : string regex to match they keyname(s) to extract

        @return list of strings, the values extracted
        """
        section_lines = section_str.split("\n")
        extracted_values = []
        key_pattern = r"LOG:\s*{}:(.+)".format(keyname)

        for line in section_lines:
            m = re.match(key_pattern, line)
            if m:
                extracted_values.append(m.group(1))

        return extracted_values

    def __get_LCF_sections_with_header(self, header_name):
        """ Get LCF data section blocks, and fitler these to retain only those
        which use the specified header

        @param header_name : a regex specifying allowable header names

        @return a list of strings. Each string is a LCF section block.
        """
        header_pattern = "LOG: {}\n".format(header_name)

        kept_sections = []

        for section in self.__get_LCF_sections():
            if re.findall(header_pattern, section):
                kept_sections.append(section)

        return kept_sections

    def __get_LCF_sections(self):
        """ Operating on stored LCF data, extract each individual section block,
        and return them as a list of strings.
        """
        data = iter(self.lf_data)
        header_pattern = "LOG: [A-Z0-9_]+"
        section_blocks = []
        section_data = []

        for line in data:
            if re.match(header_pattern, line):
                if section_data:
                    section_blocks.append('\n'.join(section_data))
                    section_data = []
            section_data.append(line)

        return section_blocks

    def get_assay_type_from_assay_ident_params(self, assay_index_number):

        lot_id_assay_params = self.get_lot_id_assay_params
        assay_type_number = 0
        assay_index_number = str(assay_index_number)

        for result in lot_id_assay_params:
            self.logging.info('Result is : {}'.format(result))
            if (assay_index_number in result["assay_index"]):
                assay_type_number = result["assay_type_number"]

        self.logging.info('Assay type number is {}'.format(assay_type_number))

        return assay_type_number

    def get_name_and_assay_identification_number_from_lot_file(self, result_index_number):
        quant_result_params = self.get_quant_result_params

        assay_name = ''
        assay_identification_number = 0

        for result in quant_result_params:

            if (result_index_number in result["resultIndex"]):
                assay_name = result["name"]
                assay_identification_number = result["assayIdentificationNumber"]

        return [assay_name, assay_identification_number]

    def read_lot_file_with_script(self, lot_file):
        self.read_lot_file(wrapped_command="file lfopen {} {}".format(lot_file, "1"))

    def get_script_from_lot_file(self, lot_file):
        self.read_lot_file_with_script(lot_file)
        script_1 = list(dropwhile(lambda x: x != "Script", self.lf_data))

        script_found = False
        final_script = None

        for s in script_1:
            if "Script Complete" in s:
                final_script = s.split(";")
                try:
                    final_script.remove("Script Complete")
                except ValueError:
                    pass

                script_found = True
                break

        assert script_found, "Script not in lot file?"

        return final_script

    def get_units_from_lot_file(self, result_index_number):
        quant_result_params = self.get_quant_result_params

        assay_units = ''

        for result in quant_result_params:
            if (result_index_number in result["resultIndex"]):
                assay_units = result["units"]

        return assay_units

    def get_quant_result_thresh_block_values(self, result_index):
        thresh_block_details = self.get_quantitative_thresholding_values

        range_thresh = 0.0
        max_diff_high = 0.0
        max_diff_range = 0.0

        for result in thresh_block_details:
            if (result_index in result["result_index"]):
                range_thresh = result["range_thresh"]
                max_diff_high = result["max_diff_high"]
                max_diff_range = result["max_diff_range"]

        return [range_thresh, max_diff_high, max_diff_range]

    @property
    def get_quant_result_params_thresholding_with_percentage_check(self):

        """
               Parse the (internally stored) Lot Cal File data for sections relating to
               LOT_ID_QUANTITATIVE_RESULT_PARAMS_THRESHOLDING_PERCENTAGE_CHECK, and return a list of objects that can be
               dereferenced by key name.

               @return a list of dict objects - The units under result index specified
               """
        all_sections = self.__get_LCF_sections_with_header(
            "LOT_ID_QUANTITATIVE_RESULT_PARAMS_THRESHOLDING_PERCENTAGE_CHECK")
        gathered_sections = []

        params_names = ["resultIndex",
                        "rangeThresh",
                        "highSensitivityAssayBitfield",
                        "maxPercentageDifferenceHighAssays",
                        "maxAbsoluteDifferenceHighAssays",
                        "percentageAbsoluteSwitchoverHighAssays",
                        "rangeAssayBitfield",
                        "maxPercentageDifferenceRange",
                        "maxAbsoluteDifferenceRangeAssays",
                        "percentageAbsoluteSwitchoverRangeAssays",
                        "displayable",
                        ]

        for section in all_sections:
            section_data = {}

            for name in params_names:
                # Keys are for mandatory values - dereference '[0]' is expected to be safe here
                # Note: We systematically are getting the first instance of the value here
                section_data[name] = self.__get_value_from_LCF_section(section, name)[0]

            gathered_sections.append(section_data)

        return gathered_sections

    def get_quant_result_params_thresh_with_percent_check_values_from_lot_file(self, result_index_number):
        quant_result_params_thresh_with_percent_check = self.get_quant_result_params_thresholding_with_percentage_check

        rangeThresh = 0
        maxPercentageDifferenceHighAssays = 0
        maxAbsoluteDifferenceHighAssays = 0
        percentageAbsoluteSwitchoverHighAssays = 0
        maxPercentageDifferenceRange = 0
        maxAbsoluteDifferenceRangeAssays = 0
        percentageAbsoluteSwitchoverRangeAssays = 0

        for result in quant_result_params_thresh_with_percent_check:

            if (result_index_number in result["resultIndex"]):
                rangeThresh = result["rangeThresh"]
                maxPercentageDifferenceHighAssays = result["maxPercentageDifferenceHighAssays"]
                maxAbsoluteDifferenceHighAssays = result["maxAbsoluteDifferenceHighAssays"]
                percentageAbsoluteSwitchoverHighAssays = result["percentageAbsoluteSwitchoverHighAssays"]
                maxPercentageDifferenceRange = result["maxPercentageDifferenceRange"]
                maxAbsoluteDifferenceRangeAssays = result["maxAbsoluteDifferenceRangeAssays"]
                percentageAbsoluteSwitchoverRangeAssays = result["percentageAbsoluteSwitchoverRangeAssays"]

        return {"rangeThresh": rangeThresh,
                "maxPercentageDifferenceHighAssays": maxPercentageDifferenceHighAssays,
                "maxAbsoluteDifferenceHighAssays": maxAbsoluteDifferenceHighAssays,
                "percentageAbsoluteSwitchoverHighAssays": percentageAbsoluteSwitchoverHighAssays,
                "maxPercentageDifferenceRange": maxPercentageDifferenceRange,
                "maxAbsoluteDifferenceRangeAssays": maxAbsoluteDifferenceRangeAssays,
                "percentageAbsoluteSwitchoverRangeAssays": percentageAbsoluteSwitchoverRangeAssays}

    def get_analytical_limits_from_lot_file(self, result_index_number):
        quant_result_params = self.get_quant_result_params

        max_analytical_units = 0
        min_analytical_units = 0

        for result in quant_result_params:

            if (result_index_number in result["resultIndex"]):
                decimals = int(result["decimals"])
                max_analytical_units = round(float(result["maxAnalyticalUnits"]), decimals)
                min_analytical_units = round(float(result["assayIdentificationNumber"]), decimals)

        return {"max_analytical_units": max_analytical_units, "min_analytical_units": min_analytical_units}

    def get_hct_compensation_parameters_from_lot_file(self):

        """
               Parse the (internally stored) Lot Cal File data for sections relating to
               LOT_ID_ASSAY_HCTCOMPENSATION_PARAMS, and return a list of objects that can be
               dereferenced by key name.

               @return a list of dict object
               """
        all_sections = self.__get_LCF_sections_with_header("LOT_ID_ASSAY_HCTCOMPENSATION_PARAMS")
        gathered_sections = []

        params_names = ["assayIndex",
                        "bloodCompatibility",
                        "thresh1",
                        "thresh2",
                        "lowCompensationRegionSlope",
                        "midCompensationRegionSlope",
                        "highCompensationRegionSlope",
                        "structLength",
                        ]

        for section in all_sections:
            section_data = {}

            for name in params_names:
                # Keys are for mandatory values - dereference '[0]' is expected to be safe here
                # Note: We systematically are getting the first instance of the value here
                section_data[name] = self.__get_value_from_LCF_section(section, name)[0]

            gathered_sections.append(section_data)

        return gathered_sections

    def get_hct_compensation_params_from_lot_file_for_assay(self, assay_index):

        hct_comp_params = self.get_hct_compensation_parameters_from_lot_file()

        T1 = ""
        T2 = ""
        low_slope = ""
        mid_slope = ""
        high_slope = ""

        for result in hct_comp_params:

            if (assay_index in result["assayIndex"]):
                T1 = float(result["thresh1"])
                T2 = float(result["thresh2"])
                low_slope = float(result["lowCompensationRegionSlope"])
                mid_slope = float(result["midCompensationRegionSlope"])
                high_slope = float(result["highCompensationRegionSlope"])

        return [T1, T2, low_slope, mid_slope, high_slope]

    @property
    def get_unit_of_measurement_header_block(self):

        """
               Parse the (internally stored) Lot Cal File data for sections relating to
               Unit of measurement header block, and return a list of objects that can be
               dereferenced by key name.

               @return a list of dict objects - The units under UoM header specified
               """
        all_sections = self.__get_LCF_sections_with_header("LOT_ID_UNIT_MEASURE_HEADER")
        gathered_sections = []
        uom_sections = {}

        params_names = ["versionNumberThisBlock",
                        "assayTypeNumber",
                        "assayName",
                        "numberUnitsSpecified",
                        "minNumberBeSelected",
                        "maxNumberBeSelected"
                        ]

        for index, section in all_sections:
            section_data = {}

            for name in params_names:
                # Keys are for mandatory values - dereference '[0]' is expected to be safe here
                # Note: We systematically are getting the first instance of the value here
                section_data[name] = self.__get_value_from_LCF_section(section, name)[0]

            gathered_sections.append(section_data)
            uom_sections[index] = section_data

        return gathered_sections, uom_sections

    @property
    def get_unit_of_measurement_unit_block(self):

        """
               Parse the (internally stored) Lot Cal File data for sections relating to
               Unit of measurement unit block, and return a list of objects that can be
               dereferenced by key name.

               @return a list of dict objects - The units under UoM units specified
               """
        all_sections = self.__get_LCF_sections_with_header("LOT_ID_UNIT_MEASURE_UNIT")

        gathered_sections = []

        params_names = ["assayTypeNumber",
                        "unitNumber",
                        "displayableParameter",
                        "selectableParameter",
                        "multiplierFromBaseUnit",
                        "offsetFromBaseUnit",
                        "noSignificantDigits",
                        "noDecimals",
                        "unitsTextString"
                        ]

        for section in all_sections:
            section_data = {}
            for name in params_names:
                # Keys are for mandatory values - dereference '[0]' is expected to be safe here
                # Note: We systematically are getting the first instance of the value here
                section_data[name] = self.__get_value_from_LCF_section(section, name)[0]

            gathered_sections.append(section_data)

        return gathered_sections

    def get_uom_units_from_lot_file_using_assay_number(self, assay_number='', unit_number='', displayed=False):
        uom_params = self.get_unit_of_measurement_unit_block

        assay_units = []
        if (assay_number is not ''):
            self.logging.debug("Checking against assay type number")
            if (unit_number is not ''):
                for result in uom_params:
                    if (assay_number in result["assayTypeNumber"]):
                        if (unit_number in result["unitNumber"]):
                            self.logging.debug("Matched unitNumber and assayTypeNumber")
                            if (displayed is True and result["displayableParameter"] is 1):
                                self.logging.debug("Matched result displayed")
                                assay_units.append(result)
                            elif (displayed is False):
                                assay_units.append(result)
                                self.logging.debug("Matched result not displayed")
                            else:
                                self.logging.debug("Matched result pass")
                        else:
                            self.logging.debug("Result doesn't unit number")
                    else:
                        self.logging.debug("Result doesn't assay number")
            else:
                self.logging.debug("Not checking unitNumber")
                for result in uom_params:
                    if (assay_number in result["assayTypeNumber"]):
                        if displayed is True:
                            if result["displayableParameter"] is '1':
                                self.logging.debug("Looking for displayed and result is")
                                assay_units.append(result)
                            else:
                                self.logging.debug("Looking for displayed but result is not")
                        elif (displayed is False):
                            self.logging.debug("Not checking result or displayed")
                            assay_units.append(result)
                    else:
                        self.logging.debug("Result doesn't assay number")
        else:
            self.logging.debug("Not checking against assay type number")
            if (unit_number is not ''):
                for result in uom_params:
                    if (unit_number in result["unitNumber"]):
                        self.logging.debug("Matched unitNumber")
                        if (displayed is True and result["displayableParameter"] is 1):
                            self.logging.debug("Matched result displayed")
                            assay_units.append(result)
                        elif (displayed is False):
                            assay_units.append(result)
                            self.logging.debug("Matched result not displayed")
                        else:
                            self.logging.debug("Matched result pass")
                    else:
                        self.logging.debug("Result doesn't unit number")
            else:
                self.logging.debug("Not checking unitNumber")
                for result in uom_params:
                    if displayed is True:
                        if result["displayableParameter"] is '1':
                            self.logging.debug("Looking for displayed and result is")
                            assay_units.append(result)
                        else:
                            self.logging.debug("Looking for displayed but result is not")
                    elif (displayed is False):
                        self.logging.debug("Not checking result or displayed")
                        assay_units.append(result)

        return assay_units
