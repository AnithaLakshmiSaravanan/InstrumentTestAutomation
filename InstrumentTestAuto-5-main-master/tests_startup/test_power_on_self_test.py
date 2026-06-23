from __future__ import absolute_import

import re

import numpy as np

from framework.application.application import spectro_scan_self_tst, disable_led_check
from framework.assay_general.base_test_general import BaseTestGeneral
from framework.immuno.immuno_constants import OK_STATUS, ERROR
from framework.test.base_constants import TEST_START, TEST_COMPLETE, ASSERTION_ERROR
from framework.util.math import calculate_cv_percentage


class TestPowerOnSelfTest(BaseTestGeneral):
    startup_log = None
    startup_log_lines = None

    @classmethod
    def setup_class(cls, **kwargs):
        cls.startup_log = super(TestPowerOnSelfTest, cls).setup_class()
        cls.startup_log_lines = cls.startup_log.replace('\r', '').split("\n")
        cls.log_start("test_power_on_self_test setup class", required_build_type="Release-CI")

    @staticmethod
    def _retrieve_float_list_from_str(s):
        """
        Given a string that has a list of floats in it, return a list of floats
        @param s: string to parse
        @return: list of floats
        """
        return [float(x) for x in str(s).split(", ")]

    @staticmethod
    def _retrieve_dict_from_str(s):
        """
        Given a string that has pairs of key=value, return a dictionary
        Quoted values are strings, other values are floats
        @param s: string to parse
        @return: dict [str -> Any]
        """
        str_dict = {x[0]: x[1] for x in [pair.split("=") for pair in str(s).split(", ")]}
        typed_dict = {}
        for key, value in str_dict.items():
            if value[0] == '"':
                # Begins with quote, it's a string
                typed_dict[key] = value.replace('"', '')
            else:
                # Otherwise, it's a float
                typed_dict[key] = float(value)
        return typed_dict

    @classmethod
    def _retrieve_ohct_stability_auditlog(cls, log):
        """
        Search backwards through auditlog until we find OHCT stability log, then extract data
        @param log: str list (audit log)
        @return: cyan_data, ir_data
        """
        AUDIT_PATTERN = r"OHCT ST STABILITY: Cyan: Raw V: \[([.,\s\d]+)\], (.*), IR: Raw V: \[([.,\s\d]+)\], (.*),"
        for line in reversed(log):
            match = re.search(AUDIT_PATTERN, line)
            if match:
                cyan_data = cls._retrieve_dict_from_str(match.group(2))
                ir_data = cls._retrieve_dict_from_str(match.group(4))
                cyan_data['Samples'] = cls._retrieve_float_list_from_str(match.group(1))
                ir_data['Samples'] = cls._retrieve_float_list_from_str(match.group(3))
                return cyan_data, ir_data

    @staticmethod
    def _retrieve_cyan_ir_samples_cvs(log):
        """Retrieve the OHCT stability check data for Cyan and IR LEDs
        Currently retrieves this information from the console log
        """

        CYAN_PATTERN = r"LED: CYAN, .* RawVolts: ([\d.]+)"
        IR_PATTERN = r"LED: IR, .* RawVolts: ([\d.]+)"

        CYAN_CV_PATTERN = r"CyanCV: (?P<CYAN_CV>[\d.]+), CyanMean: (?P<CYAN_MEAN>[\d.]+) V, CyanStability: (?P<CYAN_STABILITY>[A-Z]+)"
        IR_CV_PATTERN = r"IrCV: (?P<IR_CV>[\d.]+), IrMean: (?P<IR_MEAN>[\d.]+) V, IrStability: (?P<IR_STABILITY>[A-Z]+)"

        cyan_sample_matches = re.findall(CYAN_PATTERN, log)
        cyan_cv_matches = re.search(CYAN_CV_PATTERN, log)
        ir_sample_matches = re.findall(IR_PATTERN, log)
        ir_cv_matches = re.search(IR_CV_PATTERN, log)

        cyan_data = cyan_cv_matches.groupdict()
        cyan_data['Samples'] = [float(i) for i in cyan_sample_matches]

        ir_data = ir_cv_matches.groupdict()
        ir_data['Samples'] = [float(i) for i in ir_sample_matches]

        return cyan_data, ir_data

    @staticmethod
    def _verify_bias(actual_bias, plaque_cal, mean_diff):
        """ Calculate the bias as mean diff / plaque cal, round the values to the same number of decimal places
        then compare
        """
        expected_bias = mean_diff / plaque_cal
        rounded_bias = round(actual_bias, 4)
        rounded_expected_bias = round(expected_bias, 4)

        assert rounded_bias == rounded_expected_bias, \
            "*** Assertion fail: expected bias {!s} != actual bias {!s}".format(rounded_expected_bias, rounded_bias)

    def _message_is_in_log(self, message, auditlog=""):
        """ Returns true if the message is in the startup log or false if not
        @param auditlog must be split into lines
        """
        if auditlog == "":
            log = self.startup_log_lines
        else:
            log = auditlog

        for index, string in enumerate(log):
            if message in string:
                return True
        return False

    @staticmethod
    def _retrieve_spectro_values_for_plaque_tst():
        """Retrieve the plaque start and scan begin positions from a spectro self test log"""
        PLAQUE_START_POSITION_PATTERN = r"(?<=Start Position: )(\d*)"
        PLAQUE_END_POSITION_PATTERN = r"(?<=End Position: )(\d*)"
        SCAN_BEGIN_PATTERN = r"(?<=beginPosition                 =  )(\d*)"
        NOOF_STEPS_PATTERN = r"(?<=numberOfSteps                 =  )(\d*)"
        STEP_SIZE_PATTERN = r"(?<=stepSize                      =  )(\d*)"

        plaque_start_matches = re.findall(PLAQUE_START_POSITION_PATTERN, TestPowerOnSelfTest.startup_log)
        plaque_end_matches = re.findall(PLAQUE_END_POSITION_PATTERN, TestPowerOnSelfTest.startup_log)
        scan_begin_matches = re.findall(SCAN_BEGIN_PATTERN, TestPowerOnSelfTest.startup_log)
        noof_steps_matches = re.findall(NOOF_STEPS_PATTERN, TestPowerOnSelfTest.startup_log)
        step_size_matches = re.findall(STEP_SIZE_PATTERN, TestPowerOnSelfTest.startup_log)

        plaque_start = plaque_start_matches[0]
        plaque_end = plaque_end_matches[0]
        scan_begin_pos = scan_begin_matches[0]
        noof_steps = noof_steps_matches[0]
        step_size = step_size_matches[0]

        return int(plaque_start), int(plaque_end), int(scan_begin_pos), int(noof_steps), int(step_size)

    def test_post_ordering(self):
        """
        V5P2-SSYSREQ-22191
        When performing the power on self-tests, the instrument shall trigger self-tests in the following order:
        1) Piezo self-test
        2) Magnet self-test
        3) OHCT self-test
        4) Spectrometer self-test
        5) Heater self-test
        Each self-test is triggered sequentially after the completion of the preceding self-test,
        except for the OHCT self-test which is triggered on the condition that the magnet self-test has been triggered
        successfully.
        """
        self.logging.info('TEST START: verify startup ordering')

        piezo_messages = ['piezo_neutral{}'.format(str(i)) for i in range(1, 5)]
        post_messages = {'mag_start': 'WARN: MAGNET_SELF_TEST START', 'mag_end': 'WARN: MAGNET SELF-TEST PASSED',
                         'spec_start': 'WARN: SPECTRO_SCAN_SELF_TEST START',
                         'spec_end': 'XMSG_SPECTRO_SCAN_SELF_TEST_PASSED',
                         'piezo': 'EVENT:{SOURCE:INS,ID:11,NAME:XMSG_COMMAND_COMPLETE, PAYLOAD:{SOURCE:Fluid Ctrl Master',
                         'ohct_start': 'OPTICAL_HCT_SELF_TEST START',
                         'ohct_end': 'EVENT:{SOURCE:INS,ID:11,NAME:XMSG_COMMAND_COMPLETE, PAYLOAD:{SOURCE:OpticalHct',
                         'heater_start': 'WARN: HEATER_SELF_TEST START:1000',
                         'heater_end': 'WARN: HEATER_SELF_TEST PASSED',
                         'all_st_pass': 'Self-Tests results: OHCT 1, PIEZO 1, SPECTRO 1 , MAGNET 1, HEATER 1',
                         }
        for piezo in piezo_messages:
            post_messages[piezo] = 'LOG: Piezos sent to neutral'

        post_indexes = {'mag_start': None, 'mag_end': None, 'spec_start': None, 'spec_end': None, 'piezo': None,
                        'ohct_start': None, 'ohct_end': None, 'heater_start': None, 'heater_end': None,
                        'all_st_pass': None}

        for piezo in piezo_messages:
            post_indexes[piezo] = None

        for key in post_messages:
            post_pattern = "{}".format(post_messages[key])
            for index, string in enumerate(TestPowerOnSelfTest.startup_log_lines):
                if post_pattern in string:
                    self.logging.debug('Found {} at {}'.format(post_pattern, index))
                    post_indexes[key] = index
                    break

        for key in post_indexes:
            assert post_indexes[key] is not None, 'Value for {} is none, line might not have been found'.format(key)
            self.logging.info('Found {} message at line {}'.format(key, post_indexes[key]))

        assert post_indexes['piezo'] < post_indexes['mag_start'], 'FAIL: Piezo message after magnet started message'
        assert post_indexes['mag_start'] < post_indexes[
            'mag_end'], 'FAIL: magnet started message after magnet end message'
        assert post_indexes['mag_start'] < post_indexes[
            'ohct_start'], 'FAIL: ohct started message before magnet start message'
        assert post_indexes['ohct_start'] < post_indexes[
            'ohct_end'], 'FAIL: ohct started message after ohct end message'
        assert post_indexes['ohct_end'] < post_indexes[
            'spec_start'], 'FAIL: spectrometer started message before ohct end message'
        assert post_indexes['spec_start'] < post_indexes[
            'spec_end'], 'FAIL: spectrometer started message after spectrometer end message'
        assert post_indexes['spec_end'] < post_indexes[
            'heater_start'], 'FAIL: heater started message before spectrometer end message'
        assert post_indexes['heater_start'] < post_indexes[
            'heater_end'], 'FAIL: heater started message after heater end message'
        assert post_indexes['heater_end'] < post_indexes[
            'all_st_pass'], 'FAIL: all self test results message before heater end message'
        assert post_indexes['all_st_pass'] < post_indexes[
            'piezo_neutral1'], 'FAIL: piezo set to neutral before end of self tests'

        self.logging.info('TEST END: verify startup ordering')

    def test_ohct_self_test(self):
        """ The manual version of this test case (now obsolete) is V5P2-SSYSVRF-7488
        Test to verify that the OHCT self test runs, passes and relevant details are printed
        to the console log and audit log
        """
        self.logging.info("*** TEST START: verify OHCT self test")

        CONSOLE_PATTERNS = [("Cyan Pass", r"XMSG_OHCT_ST_PASS, PAYLOAD:{CyanResult: OHCT_ST_PASS"),
                            ("IR Pass", r"XMSG_OHCT_ST_PASS, PAYLOAD:{IrResult: OHCT_ST_PASS"),
                            ("OHCT overall pass", r"Self-Tests results: OHCT 1")]

        RED_LED_PATTERN = r"XMSG_OHCT_ST_PASS, PAYLOAD:{LED: 2"

        AUDITLOG_PATTERNS = [("start", r"OPTICAL_HCT_SELF_TEST START"),
                             ("results",
                              r"OPTICAL_HCT_SELF_TEST: Results: CYAN = OHCT_ST_PASS, IR = OHCT_ST_PASS, RED = OHCT_ST_INVALID"),
                             ("cyan values", r"CYAN: locationOfMaxima"),
                             ("IR values", r"IR: locationOfMaxima")]

        for message_name, message in CONSOLE_PATTERNS:
            assert self._message_is_in_log(message), "*** Assertion error: {} not found in startup log".format(
                message_name)

        # Red LED is no longer used, so verify that it isn't
        assert self._message_is_in_log(
            RED_LED_PATTERN) is False, "*** Assertion error: LED Red 2 unexpectedly found in start up log"

        auditlog = self.read_auditlog_file()

        for message_name, message in AUDITLOG_PATTERNS:
            assert self._message_is_in_log(message, auditlog), \
                "*** Assertion error: OHCT self test {} message not found in start up log".format(message_name)

        self.logging.info("*** TEST END: verify OHCT self test")

    def test_ohct_stability(self):
        """
        Calculate the CV of the Cyan samples, and CV of the IR samples, verify they match the CV that the SW calculated.
        Needs update to V5P2-SSYSVRF-15908 in Jama
        """
        SAMPLE_TOLERANCE = 0.0001
        CV_TOLERANCE = 0.01

        self.logging.info(TEST_START + "OHCT stability CV calculation")
        cyan_data, ir_data = self._retrieve_cyan_ir_samples_cvs(self.startup_log)
        audit_log = self.read_auditlog_file()
        cyan_audit_data, ir_audit_data = self._retrieve_ohct_stability_auditlog(audit_log)

        assert np.allclose(cyan_data['Samples'], cyan_audit_data['Samples'], atol=SAMPLE_TOLERANCE),  (
                ASSERTION_ERROR + "Cyan data from console {} and audit log {} does not match".format(
                    cyan_data['Samples'], cyan_audit_data['Samples'])
        )
        assert np.allclose(ir_data['Samples'], ir_audit_data['Samples'], atol=SAMPLE_TOLERANCE), (
                ASSERTION_ERROR + "IR data from console {} and audit log {} does not match".format(
                    ir_data['Samples'], ir_audit_data['Samples'])
        )
        assert np.isclose(float(cyan_data['CYAN_CV']), cyan_audit_data['CV'], atol=CV_TOLERANCE), (
                ASSERTION_ERROR + "CV from console {} and audit log {} do not match".format(
                    float(cyan_data['CYAN_CV']), cyan_audit_data['CV'])
        )
        assert np.isclose(float(ir_data['IR_CV']), ir_audit_data['CV'], atol=CV_TOLERANCE), (
                ASSERTION_ERROR + "CV from console {} and audit log {} do not match".format(
                    float(ir_data['IR_CV']), ir_audit_data['CV'])
        )

        self.logging.info("Cyan Samples: {}".format(cyan_data['Samples']))
        self.logging.info("IR Samples: {}".format(ir_data['Samples']))

        expected_cyan_cv = calculate_cv_percentage(cyan_data['Samples'])
        expected_ir_cv = calculate_cv_percentage(ir_data['Samples'])

        actual_cyan_cv = float(cyan_data['CYAN_CV'])
        actual_ir_cv = float(ir_data['IR_CV'])

        assert np.isclose(expected_cyan_cv, actual_cyan_cv, atol=CV_TOLERANCE), \
            ASSERTION_ERROR + "Actual cyan CV {} != expected {}".format(actual_cyan_cv, expected_cyan_cv)
        assert np.isclose(expected_ir_cv, actual_ir_cv, atol=CV_TOLERANCE), \
            ASSERTION_ERROR + "Actual IR CV {} != expected {}".format(actual_ir_cv, expected_ir_cv)

        assert cyan_data['CYAN_STABILITY'] == "STABLE", ASSERTION_ERROR + "CYAN LED not stable"
        assert ir_data['IR_STABILITY'] == "STABLE", ASSERTION_ERROR + "IR LED not stable"
        assert cyan_audit_data[
                   'Stability'] == "STABLE", ASSERTION_ERROR + "CYAN LED not stable (according to audit log)"
        assert ir_audit_data['Stability'] == "STABLE", ASSERTION_ERROR + "IR LED not stable (according to audit log)"

        self.logging.info(TEST_COMPLETE + "OHCT stability CV calculation")

    def test_spectro_bias_calc(self):
        """ Implementation of manual test case V5P2-SSYSVRF-7878 (now obsolete).
        Verify spectrometer bias is calculated as meanDiff/plaqueCal
        """
        SPECTRO_ST_COMPLETE_MSG = r"XMSG_SPECTRO_SCAN_SELF_TEST_PASSED"

        self.logging.info("*** TEST START: verify spectro bias calculation test")

        plaque_cal, mean_diff, bias = self._retrieve_plaque_cal_mean_diff_bias(self.startup_log)
        self._verify_bias(bias, plaque_cal, mean_diff)

        self.wait_for_serial_output(OK_STATUS, wrapped_command=disable_led_check())
        output = self.wait_for_serial_output(SPECTRO_ST_COMPLETE_MSG, wrapped_command=spectro_scan_self_tst(),
                                             timeout=80, error_condition=ERROR)

        plaque_cal, mean_diff, bias = self._retrieve_plaque_cal_mean_diff_bias(output)

        self._verify_bias(bias, plaque_cal, mean_diff)

        self.logging.info("*** TEST END: verify spectro bias calculation test")

    def test_spectro_st_plaque_start_stop(self):
        """ Implementation of manual test case V5P2-SSYSVRF-15394 (now obsolete)
        """
        self.logging.info("*** TEST START: verify spectro self test calculates plaque start and stop positions")
        self_test_step_size = 10  # V5P2-SSYSREQ-15535
        plaque_start, plaque_end, scan_begin_pos, noof_steps, step_size = self._retrieve_spectro_values_for_plaque_tst()

        assert step_size == self_test_step_size, (
                ASSERTION_ERROR + "Expected step size {}, got {}".format(self_test_step_size, step_size))

        assert scan_begin_pos == plaque_start, \
            "*** Assertion error: Scan begin position for test {!s} doesn't match the plaque start position {!s}".format(
                scan_begin_pos, plaque_start)

        scan_end_pos = scan_begin_pos + ((noof_steps - 1) * step_size)

        assert scan_end_pos == plaque_end, \
            "*** Assertion error: Scan end position {!s} does not match plaque end position{!s}".format(scan_end_pos,
                                                                                                        plaque_end)

        self.logging.info("*** TEST COMPLETE: verify spectro self test calculates plaque start and stop positions")

    def test_spectro_st_audit_log(self):
        """ The manual version of this test case is V5P2-SSYSVRF-6258 (first half)
        Test to verify that the audit log captures the spectro self test result
        """
        purpose = "verify Spectro St audit log"
        self.logging.info("*** TEST START: {}".format(purpose))

        AUDITLOG_PATTERNS = [("self test pass", r"OK_STATUS | SPECTRO_SCAN_SELF_TEST: Result: SPECTRO_ST_PASS"),
                             ("mean diff", r"INFO | SpectroST: MeanDiff: "),
                             ("PlaqueCal", r"PlaqueCal: "),
                             ("WarmUpTime", r"WarmUpTime: "),
                             ("Bias", r"Bias: ")
                             ]

        auditlog = self.read_auditlog_file()

        for message_name, message in AUDITLOG_PATTERNS:
            assert self._message_is_in_log(message, auditlog), \
                "*** Assertion error: Spectro self test {} message not found in start up log".format(message_name)

        self.logging.info("*** TEST END: {}".format(purpose))
