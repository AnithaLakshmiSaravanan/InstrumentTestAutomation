from __future__ import absolute_import
import six.moves.configparser
import six
if six.PY2:
    from StringIO import StringIO
import json
import os
import pprint as pp
import re
import sys
if sys.version_info.major >= 3 and sys.version_info.minor >= 3:
    # noinspection PyCompatibility
    from collections.abc import Mapping
    OrderedDict = dict
else:
    from collections import Mapping, OrderedDict

from datetime import datetime, timedelta

from framework.test.nottest import nottest

from framework.assay_general.Serial_Output import SerialOutput
from framework.test.test import BaseTestCase
from framework.test.test import JSON_RESULTS_FILE_EXT


@nottest
class TestResultFile(SerialOutput):
    """
        This class extends the cleaned serial output from the "tr show"
        command, and makes the various fields and data available for query.
    """

    def __init__(self, test_result_set, result_num=True):
        if result_num:
            trsStr = BaseTestCase.wait_for_serial_output("STATUS:OK_STATUS",
                                                         timeout=5,
                                                         wrapped_command="tr show {}".format(test_result_set))
        else:
            trsStr = test_result_set

        super(TestResultFile, self).__init__(trsStr)

        # constants
        self.test_result_structure_delim = "-----------------------------------------------------------"
        self.result_section_delim = "------"
        self.result_sections = ["PATIENT", "REQUESTOR", "USER", "INSTRUMENT", "MEASUREMENTS", "COMMENT"]

        # convert the incoming data
        self.tr_data = self._convert_trshow_to_config()

        # instrument serial number appears incorrect, so add new string entry to results
        output = BaseTestCase.wait_for_serial_output("STATUS:OK_STATUS",
                                                     timeout=5,
                                                     wrapped_command="INS INS_SERIAL_NUM_GET")

        m = re.search(r'RSP:{TYPE:INS_SERIAL_NUM_GET, STATUS:OK_STATUS, PAYLOAD:{(.+?)}}', output)
        if m:
            serial_num_str = m.group(1)
        else:
            serial_num_str = "not_found"

        self.logging.debug("Adding SerialNumberString to results: {}".format(serial_num_str))
        self.tr_data.set("INSTRUMENT", "SerialNumberString", str(serial_num_str))

        self._dump_test_results_to_json_file()

    @property
    def _output_result_file_data(self):
        self.logging.debug("Converted TR SHOW Output is:\n\n{}".format(self.serial_string))
        return None

    def __eq__(self, other):
        """ Compare ConfigParser key/value pairs or the reflected operation (e.g., for derived classes) """
        if not isinstance(other, TestResultFile):
            # Return "rich comparison" special value
            return NotImplemented
        return self._convert_config_to_dict() == other._convert_config_to_dict()

    def __ne__(self, other):
        """ Delegate to __eq__() and invert the result (default Python 3 behaviour) """
        eq = self == other
        if eq is NotImplemented:
            return NotImplemented
        return not eq

    def __lt__(self, other):
        """ `self` is a proper subset of `other` """
        if not isinstance(other, TestResultFile):
            # Return "rich comparison" special value
            return NotImplemented
        return self.__is_proper_subset(other)

    def __le__(self, other):
        """ `self` is a subset of `other` """
        if not isinstance(other, TestResultFile):
            # Return "rich comparison" special value
            return NotImplemented
        return self == other or self.__is_proper_subset(other)

    def __gt__(self, other):
        """ `self` is a proper superset of `other` """
        if not isinstance(other, TestResultFile):
            # Return "rich comparison" special value
            return NotImplemented
        return other.__is_proper_subset(self)

    def __ge__(self, other):
        """ `self` is a superset of `other` """
        if not isinstance(other, TestResultFile):
            # Return "rich comparison" special value
            return NotImplemented
        return self == other or other.__is_proper_subset(self)

    def __is_proper_subset(self, other):
        """ Check if ConfigParser key/value pairs in `self` are strictly contained in `other`

           note::
            This is not the same as `self == other`, since the comparison is not exact.
            `other` must have additional key/value pairs which are not in `self`.

        """

        def _iter_subset_comparison(a, b):
            """ Check if all key/value pairs of `a` are also key/value pairs of `b` """
            for key in a.keys():
                if key not in b:
                    yield False
                elif isinstance(a[key], Mapping) and isinstance(b[key], Mapping):
                    for result in _iter_subset_comparison(a[key], b[key]):
                        yield result
                else:
                    yield a[key] == b[key]

        if not isinstance(other, TestResultFile):
            # Return "rich comparison" special value
            return NotImplemented
        return self != other and all(
            _iter_subset_comparison(self._convert_config_to_dict(), other._convert_config_to_dict()))

    def _convert_config_to_dict(self):
        """ Convert test results from config format to a dictionary """
        return {section: OrderedDict(self.tr_data.items(section)) for section in self.tr_data.sections()}

    def _dump_test_results_to_json_file(self):
        """ Convert test results from config format and store as json """

        # Get current nose test name
        filename = BaseTestCase.get_current_test_filename() + JSON_RESULTS_FILE_EXT

        workspace = os.getenv("WORKSPACE", "")
        results_folder = os.path.join(workspace, "uut_results")
        try:
            if not os.path.isdir(results_folder):
                os.makedirs(results_folder)
        except OSError:
            self.logging.debug("ERROR: Cannot create uut json results folder: " + results_folder)

        full_path = os.path.join(results_folder, filename)

        # Convert config formatted data to json
        config_parser_dict = self._convert_config_to_dict()

        self.logging.debug("Test Results as json:")
        self.logging.debug(pp.pformat(config_parser_dict))
        self.logging.debug("*** json output complete")
        try:
            self.logging.debug("*** Opening file to write:")
            with open(full_path, 'w') as out_fp:
                json.dump(config_parser_dict, out_fp, indent=4, sort_keys=True)
        except IOError:
            self.logging.debug("ERROR: Cannot write uut json results file")

    def _convert_trshow_to_config(self):
        """ Convert the input serial data into a ConfigParser object
        """
        trs_list = []
        trl = self.serial_string.split("\n")
        # remove trailing whitespace and line-terminating commas
        for line in trl:
            line = line.strip()
            if line.endswith(","):
                line = line[:-1]

            trs_list.append(line)

        # Drop Blank Lines and Convert the results sections
        trl = trs_list[:]
        trs_list = []
        drop_next_delim = False

        for line in trl:
            if len(line) == 0:
                pass

            elif line.startswith("RESULT "):
                trs_list.pop()
                result_tokens = line.split(" ")
                result_section = "_".join(result_tokens[0:2])
                result_status = result_tokens[2] if len(result_tokens) == 3 else " ".join(result_tokens[2:])
                trs_list.append("\n[" + result_section + "]")
                trs_list.append("Status = {}".format(result_status.replace("(", "").replace(")", "")))
                drop_next_delim = True

            elif (line == self.result_section_delim) and drop_next_delim:
                drop_next_delim = False

            else:
                trs_list.append(line)

        self.serial_string = "\n".join(trs_list)

        # Extract the data section
        self.serial_string = "[SEQUENCE]\n" + self.serial_string.split(self.test_result_structure_delim)[2].strip()

        # Convert to a Config Structure(excl Results Sections)
        for section in self.result_sections:
            searchStr = "{}\n{}\n{}".format(self.result_section_delim, section, self.result_section_delim)
            replaceStr = "\n[{}]".format(section)
            self.serial_string = self.serial_string.replace(searchStr, replaceStr)

        cp = six.moves.configparser.RawConfigParser()
        if six.PY2:
            cp.readfp(StringIO(self.serial_string))
        else:
            cp.read_string(self.serial_string)

        for section in cp.sections():
            for item in cp.items(section):
                if '"' in item[1]:
                    updatedValue = item[1].replace('"', '')
                    cp.set(section, item[0], updatedValue)

        return cp

    @property
    def tst_sequence_number(self):
        val = self.tr_data.getint("SEQUENCE", "testSequenceNumber")
        return val

    @tst_sequence_number.setter
    def tst_sequence_number(self, sequence_number):
        self.tr_data.set("SEQUENCE", "testSequenceNumber", str(sequence_number))

    @property
    def tst_type_number(self):
        val = self.tr_data.getint("SEQUENCE", "nTestTypeNumber")
        return val

    @property
    def time_of_tst(self):
        val = self.tr_data.get("SEQUENCE", "TimeOfTest")
        tstTime = datetime.strptime(val, '%a %b %d %H:%M:%S %Y')
        return tstTime

    @time_of_tst.setter
    def time_of_tst(self, tstTime):  # tstTime must be DateTime object
        time_of_test = tstTime.strftime("%a %b %d %H:%M:%S %Y")
        self.tr_data.set("SEQUENCE", "TimeOfTest", time_of_test)

    @property
    def instrument_calibration_result(self):
        return self.tr_data.getfloat("INSTRUMENT", "nInstrumentCalibrationResult")

    @property
    def instrument_calibration_status(self):  # 0 Good, 1 Bad, 2 Illegal, 3 Error
        return self.tr_data.getint("INSTRUMENT", "instrumentCalibrationStatus")

    @property
    def sample_type(self):
        val = self.tr_data.get("SEQUENCE", "SampleType")
        val = val.split(" ")[1].strip()
        return val

    @property
    def total_number_of_measurements(self):
        val = self.tr_data.getint("MEASUREMENTS", "totalnumberofmeasurements")
        return val

    @property
    def tst_device_lot_number(self):
        val = self.tr_data.getint("MEASUREMENTS", "testDeviceLotNumber")
        return val

    @property
    def control_liquid_lot_number(self):
        val = self.tr_data.getint("MEASUREMENTS", "controlLiquidLotNumber")
        return val

    @property
    def full_qc_number(self):
        """ Get the full quality control number from the test result
        e.g. 1000-0000-0000-0122
        """
        val = self.tr_data.get("MEASUREMENTS", "qualityControlNumber")
        return val

    @property
    def control_level_number(self):
        val = self.tr_data.getint("MEASUREMENTS", "controlLevelNumber")
        return val

    @property
    def tst_device_sequence_number(self):
        val = self.tr_data.getint("MEASUREMENTS", "testDeviceSequenceNumber")
        return val

    @property
    def tst_error_code(self):
        val = self.tr_data.getint("MEASUREMENTS", "testErrorCode")
        return val

    @property
    def tst_purpose(self):
        val = self.tr_data.get("MEASUREMENTS", "testPurpose")
        val = val.split(":")[1].strip()
        return val

    @property
    def expiry_time(self):
        val = self.tr_data.get("MEASUREMENTS", "ExpiryTime")
        expTime = datetime.strptime(val, '%a %b %d %H:%M:%S %Y')
        return expTime

    @property
    def instrument_serial_number(self):
        val = self.tr_data.getint("INSTRUMENT", "serialNumber")
        return val

    @property
    def patient_search_id(self):
        val = self.tr_data.getint("PATIENT", "patientSearchId")
        return val

    @patient_search_id.setter
    def patient_search_id(self, search_id):
        self.tr_data.set("PATIENT", "patientSearchId", str(search_id))

    @property
    def patient_surname(self):
        val = self.tr_data.get("PATIENT", "surname")
        return val

    @property
    def patient_forename(self):
        val = self.tr_data.get("PATIENT", "forename")
        return val

    @property
    def user_accept_reject(self):
        """
        Returns: 1 if accepted, 0 if rejected
        """
        val = self.tr_data.getint("COMMENT", "fUserAcceptOrReject")
        return val

    @property
    def free_form_comment_text(self):
        val = self.tr_data.get("COMMENT", "freeFormCommentText")
        return val

    @property
    def qc_override_comment_text(self):
        val = self.tr_data.get("COMMENT", "qcOverrideCommentText")
        return val

    @property
    def autosaved(self):
        """
        Returns: 1 if the result was auto-saved, 0 otherwise
        """
        val = self.tr_data.getint("COMMENT", "fResultWasAutoSaved")
        return val

    @property
    def user_name(self):
        val = self.tr_data.get("USER", "name")
        return val

    @property
    def result_block_numbers(self):
        res_block_list = []
        cfg_sections = self.tr_data.sections()
        res_block_pattern = re.compile(r"RESULT_(\d+)")

        for cfg_section in cfg_sections:
            m = res_block_pattern.match(cfg_section)
            if m:
                res_block_list.append(int(m.group(1)))

        res_block_list.sort()
        return res_block_list

    @property
    def overall_qc_status(self):
        val = str(self.tr_data.get("MEASUREMENTS", "fQCOverall"))
        return val

    def result_x_int_option(self, block_number, option):
        """ Get the Integer data for the required option
            from the indicated result block
        """
        try_section = "RESULT_{}".format(block_number)
        retVal = -1

        if try_section in self.tr_data.sections():
            retVal = self.tr_data.getint(try_section, option)

        return retVal

    def result_x_float_option(self, block_number, option):
        """ Get the Floating Point data for the required option
            from the indicated result block
        """
        try_section = "RESULT_{}".format(block_number)
        retVal = -1

        if try_section in self.tr_data.sections():
            retVal = self.tr_data.getfloat(try_section, option)

        return retVal

    def result_x_option(self, block_number, option):
        """ Get the string data for the required option
            from the indicated result block
        """
        try_section = "RESULT_{}".format(block_number)
        retVal = None

        if try_section in self.tr_data.sections():
            retVal = self.tr_data.get(try_section, option)

        return retVal

    def result_x_measurement_number(self, block_number):
        """ Get the measurement (reading) number from the indicated result block
        """
        return self.result_x_int_option(block_number, "readingNumber")

    def result_x_assay_number(self, block_number):
        """ Get the assay number from the indicated result block
        """
        return self.result_x_int_option(block_number, "nAssayNumber")

    def result_x_assay_function(self, block_number):
        """ Get the assay function from the indicated result block
        """
        return self.result_x_int_option(block_number, "eAssayFunction")

    def result_x_display_position(self, block_number):
        """ Get the display position from the indicated result block
        """
        return self.result_x_int_option(block_number, "eDisplayPosition")

    def result_x_error_code(self, block_number):
        """ Get the error code from the indicated result block
        """
        return self.result_x_int_option(block_number, "eErrorCode")

    def result_x_quantitative_results_in_standard_units(self, block_number):
        """ Get the quantitative results as read in  from the indicated result block
        """
        return self.result_x_float_option(block_number, "QuantitativeResultAsReadInStandardUnits")

    def result_x_conversion_factor(self, block_number):
        """ Get the conversion factor from the indicated result block
        """
        cFac = self.result_x_option(block_number, "ConversionFactor")
        convFactor = float(cFac) if "." in cFac else int(cFac)
        return convFactor

    def result_x_analytical_range_upper_limit(self, block_number):
        """ Get the analytical range upper limit from the indicated result block
        """
        return self.result_x_float_option(block_number, "AnalyticalRangeUpperLimit")

    def result_x_analytical_range_lower_limit(self, block_number):
        """ Get the analytical range lower limit from the indicated result block
        """
        return self.result_x_float_option(block_number, "AnalyticalRangeLowerLimit")

    def result_x_raw_value(self, block_number):
        """ Get the raw value from the indicated result block
        """
        return self.result_x_float_option(block_number, "Raw")

    def result_x_raw_signal_value(self, block_number):
        """ Get the raw signal value from the indicated result block
        """
        return self.result_x_float_option(block_number, "RawSignalValue")

    def result_x_assay_name(self, block_number):
        """ Get the assay name from the indicated result block
        """
        return self.result_x_option(block_number, "assayName")

    def result_x_type(self, block_number):
        """ Get the assay name from the indicated result block
        """
        return self.result_x_option(block_number, "Type")

    def result_x_quantitative_standard_unit_text(self, block_number):
        """ Get the quantitative standard unit text from the indicated result block
        """
        return self.result_x_option(block_number, "quantitativeStandardUnitsText")

    def result_x_qc_pass_or_fail(self, block_number):
        """ Get the quantitative standard unit text from the indicated result block
        """
        return self.result_x_option(block_number, "ePassOrFailIfQCTestUse")

    def result_x_quantitative_standard_value_text(self, block_number):
        """ Get the quantitative standard value text from the indicated result block.
        Block numbers are 0 based
        """
        return self.result_x_option(block_number, "quantitativeStandardValueText")

    def result_x_indicated_value_text(self, block_number):
        """ Get the indicated value text (that is displayed on screen) from the indicated result block.
        Block numbers are 0 based
        """
        return self.result_x_option(block_number, "indicatedValueText")

    def result_x_qualitative_result_text(self, block_number):
        """ Get the quantitative standard value text from the indicated result block
        """
        return self.result_x_option(block_number, "qualitativeResultText")

    def result_x_units_value_text(self, block_number):
        """ Get the units value and units text from the indicated result block
        @return result_units_value, dictionary containing key value pairs of quantitativeStandardValueText,
        quantitativeStandardUnitsText, indicatedValueText and indicatedUnitsText
        """
        quantitativeStandardValueText = self.result_x_option(block_number, "quantitativeStandardValueText")
        quantitativeStandardUnitsText = self.result_x_option(block_number, "quantitativeStandardUnitsText")
        indicatedValueText = self.result_x_option(block_number, "indicatedValueText")
        indicatedUnitsText = self.result_x_option(block_number, "indicatedUnitsText")

        result_units_value = {"quantitativeStandardValueText": quantitativeStandardValueText,
                              "quantitativeStandardUnitsText": quantitativeStandardUnitsText,
                              "indicatedValueText": indicatedValueText, "indicatedUnitsText": indicatedUnitsText}
        self.logging.info("result_units_value: {}".format(result_units_value))

        return result_units_value

    def result_x_units_qualitative(self, block_number):
        """ Get the units value and units text from the indicated result block
        @return result_units_value, dictionary containing key value pairs of quantitativeStandardValueText,
        quantitativeStandardUnitsText, indicatedValueText and indicatedUnitsText
        """
        quantitativeStandardValueText = self.result_x_option(block_number, "quantitativeStandardValueText")
        quantitativeStandardUnitsText = self.result_x_option(block_number, "quantitativeStandardUnitsText")
        indicatedValueText = self.result_x_option(block_number, "indicatedValueText")
        indicatedUnitsText = self.result_x_option(block_number, "indicatedUnitsText")
        qualitativeresulttext = self.result_x_option(block_number, "qualitativeresulttext")

        result_units_value = {"quantitativeStandardValueText": quantitativeStandardValueText,
                              "quantitativeStandardUnitsText": quantitativeStandardUnitsText,
                              "indicatedValueText": indicatedValueText, "indicatedUnitsText": indicatedUnitsText,
                              "qualitativeresulttext": qualitativeresulttext}
        self.logging.info("result_units_value: {}".format(result_units_value))

        return result_units_value

    def get_dict_differences(self, dict1, dict2, dict1_name="first", dict2_name="second", _path=""):
        """
        Given two results as (nested) dictionaries, return the precise differences.
            @param dict1: dict: nested dictionary to compare
            @param dict2: dict: nested dictionary to compare
            @param dict1_name: Optional str: descriptive name for dict1
            @param dict2_name: Optional str: descriptive name for dict2
            @param _path: Optional str: do not use, internal recursion parameter to track dictionary hierarchy
        """
        differences = {}

        # Check keys in dict1
        for key in dict1:
            current_path = f"{_path}.{key}" if _path else key
            if key not in dict2:
                differences[current_path] = {f"only_in_{dict1_name}": dict1[key]}
            else:
                if isinstance(dict1[key], dict) and isinstance(dict2[key], dict):
                    # Recursively check nested dictionaries
                    nested_diff = self.get_dict_differences(dict1[key], dict2[key],
                                                            dict1_name, dict2_name, current_path)
                    differences.update(nested_diff)
                elif dict1[key] != dict2[key]:
                    differences[current_path] = {dict1_name: dict1[key], dict2_name: dict2[key]}

        # Check keys in dict2 that weren't in dict1
        for key in dict2:
            current_path = f"{_path}.{key}" if _path else key
            if key not in dict1:
                differences[current_path] = {f"only_in_{dict2_name}": dict2[key]}

        return differences

    def is_matching(self, other, this_name="actual", other_name="expected"):
        """
        Almost override equal.  Allow time of test to be within 1s and don't compare serialnumber as it doesn't
        currently work, see POCBUG-1132
        @param other: TestResultFile: object to compare.
        @param this_name: Optional str: descriptive name for "this" result
        @param other_name: Optional str: descriptive name for "other" result
        @return: bool: True if results match.
        """
        if not isinstance(other, TestResultFile):
            # Return "rich comparison" special value
            return NotImplemented

        if (self.time_of_tst - other.time_of_tst) < timedelta(seconds=1):
            this_dict = self._convert_config_to_dict()
            other_dict = other._convert_config_to_dict()
            del this_dict['SEQUENCE']['timeoftest']
            del other_dict['SEQUENCE']['timeoftest']
            del this_dict['INSTRUMENT']['serialnumber']
            del other_dict['INSTRUMENT']['serialnumber']
            result = this_dict == other_dict
            if not result:
                diff = self.get_dict_differences(this_dict, other_dict, dict1_name=this_name, dict2_name=other_name)
                self.logging.info(f"*** Results do not match")
                self.logging.info(f"*** Differences: {diff}")
            return result
        return False
