from __future__ import absolute_import

import re

from framework.application.application import spectro_scan_self_tst
from framework.application.constants import SPECTRO_ST_COMPLETED, SPECTRO_ST_PASSED
from framework.eeprom.base_test_eeprom import BaseTestEeprom
from framework.immuno.immuno_constants import ERROR
from framework.test.base_constants import OK_STATUS, TEST_START, TEST_COMPLETE, ASSERTION_ERROR, TEST_STEP, \
    WARMUP_MSG

BIAS_REGEXP = r"(?<=Bias: )([0|1]\.\d+)"
SPECTRO_ST_TIMEOUT = 550
PAYLOAD_DATA_PATTERN = r'RSP.*PAYLOAD\:\{.*=\s(.*)\}}.*'
FULL_SCAN_STEPS = 66
SMALL_SCAN_STEPS = 11
PLAQUE_POS_CALC_MSG = "LOG: Calculating internal plaque start and stop positions"
SPECTRO_SCAN_NUM_STEPS_PATTERN = r"  numberOfSteps                 =  (\d+)"
PIEZO_STARTUP_MSG = "LOG: MEAS STATE ST: First Warm Up, sending Piezos to max position"
PIEZO_WARMUP_UNSUPPORTED = "ERROR: MEAS STATE IDLE: WARM UP REQUESTED NOT SUPPORTED - Piezos not moving"
AUDITLOG_BIAS_BEFORE_REGEX = r"(\| INFO \| SpectroST before WarmUp: MeanDiff: \d+\.\d+, PlaqueCal: \d+, Bias: )(\d.\d+)"
AUDITLOG_BIAS_FINAL_REGEX = r"(\| INFO \| SpectroST: MeanDiff: \d+\.\d+, PlaqueCal: \d+, Bias: )(\d.\d+)"
AUDITLOG_ANTIPATTERNS = [
    ("SpectroST ENG", ASSERTION_ERROR + "Engineering build indicator present, build should be an RC"),
]
SPECTRO_BIAS_LOWER_LIMIT = 0.9
SPECTRO_BIAS_HIGHER_LIMIT = 1.0
SPECTRO_LOG_REGEXP = re.compile(
    r"\[(?P<time>[0-9:.\-T]+)]LOG: (?P<log>SpectroST Warm Begin for|SpectroST Warm End: Instrument warmup total time)",
    flags=re.MULTILINE)


class TestSpectroSelfTestWarmUp(BaseTestEeprom):
    """ Checks of the spectrometer self test warm up routine. """

    st_log = ""

    def teardown(self):
        self.disable_piezo_logging()

    @classmethod
    def _retrieve_all_biases(cls, log):

        bias_matches = re.findall(BIAS_REGEXP, log)
        bias_list = [float(bias) for bias in bias_matches]
        cls.logging.info("List of biases = {}".format(bias_list))

        return bias_list

    @classmethod
    def _get_timestamp_pairs(cls, warmup_lines):
        begin_times = []
        end_times = []
        for timestamp, log in warmup_lines:
            time = cls.console_datetime(timestamp)
            if "Begin" in log:
                begin_times.append(time)
            elif "End:" in log:
                end_times.append(time)
            else:
                continue

        return list(zip(begin_times, end_times))

    def _run_spectro_st(self):
        self.disable_led_check()

        cmd_spectro_self_test = spectro_scan_self_tst()
        TestSpectroSelfTestWarmUp.st_log = TestSpectroSelfTestWarmUp.wait_for_serial_output(SPECTRO_ST_COMPLETED,
                                                                                            timeout=SPECTRO_ST_TIMEOUT,
                                                                                            wrapped_command=cmd_spectro_self_test,
                                                                                            clear_timestamps=False)
        return True

    def _get_response_payload(self, command):
        response = self.wait_for_serial_output("STATUS:OK_STATUS", timeout=10, test_step=True,
                                               wrapped_command=command)

        assert response, 'ERROR: cannot get backup calibration parameter'

        payload_data = re.search(PAYLOAD_DATA_PATTERN, response)
        assert payload_data is not None, 'ERROR: cannot get response payload data for command: ' + command

        self.logging.info('PAYLOAD: ' + str(payload_data.group(1)))
        return payload_data.group(1)

    def _spectro_self_tst_set_calibration(self, parameter, value):
        cmd = "INS SPECTRO_SELF_TEST_SET_{} {}".format(parameter, value)
        self.wait_for_serial_output(OK_STATUS, wrapped_command=cmd, error_condition=ERROR)

    def _spectro_self_tst_get_calibration(self, parameter):
        cmd = "INS SPECTRO_SELF_TEST_GET_{}".format(parameter)
        return self._get_response_payload(cmd)

    def _get_piezo_voltages(self):
        cmd = "INS PV"
        resp = self.wait_for_serial_output(OK_STATUS, wrapped_command=cmd, error_condition=ERROR)
        matches = re.search(r"{PIEZO VOLTAGES: \[(.*)]", resp)
        if matches:
            piezo_data = matches.group(1).split(", ")
            return [float(voltage) for voltage in piezo_data]

    def test_spectro_self_test_startup_warmup(self):
        """ Based on Manual Jama test case V5P2-SSYSVRF-15074 (now historical)
        * Move piezos as part of the spectrometer self-test warm up when the self test is run at start up.
            This was re-implemented in M2.9 to resolve POCBUG-2022
        * The plaque position is only calculated once.
        * The spectrometer scan size is initially 66 steps, then 41 steps thereafter (we scan the full plaque at the
            start of the test, then only the area of interest for subsequent scans.)
        * Check initial and final bias values from the console log match those in the audit log. (V5P2-SSYSVRF-15073)

        Run the power-on self test with spectrometer warm up taking place.

        API version should not move piezos, tested in test_spectro_self_test_api_warmup, below.
        """

        self.logging.info(TEST_START + "Spectrometer Startup Self Test Warmup")

        self.recalibrate_target_bias(0.88)

        startup_log = self.restart_uut()

        self.logging.info("*** STARTUP LOG ***: \n{}\n *** END STARTUP LOG ***".format(startup_log))

        bias_list = self._retrieve_all_biases(startup_log)

        assert WARMUP_MSG in startup_log, \
            "Instrument must enter warmup to proceed"

        piezo_match = re.search(PIEZO_STARTUP_MSG, startup_log)
        assert piezo_match, ASSERTION_ERROR + "No Piezo move message found. Initial bias: {}".format(bias_list[0])

        self.logging.info(TEST_STEP + "Check plaque position is only calculated once")
        match = re.findall(PLAQUE_POS_CALC_MSG, startup_log)
        assert len(match) == 1, ASSERTION_ERROR + "Plaque position was calculated more than once"

        self.logging.info(TEST_STEP + "Check that full scan is only done once, then smaller scans after")
        match = re.findall(SPECTRO_SCAN_NUM_STEPS_PATTERN, startup_log)
        assert int(match[0]) == FULL_SCAN_STEPS, (ASSERTION_ERROR + "Expected {} steps, Actual {} steps".format(
            FULL_SCAN_STEPS, match[0]))

        for num_steps in match[2:]:  # numberOfSteps is printed twice per scan, so first 2 matches are the first scan
            assert int(num_steps) == SMALL_SCAN_STEPS, (ASSERTION_ERROR + "Expected {} steps, Actual {} steps".format(
                SMALL_SCAN_STEPS, num_steps))

        assert PIEZO_WARMUP_UNSUPPORTED not in startup_log, "Warmup piezos should be supported"

        self.logging.info(TEST_STEP + "Check that piezos are neutral")
        piezos = self._get_piezo_voltages()
        assert all([round(voltage, 0) == 30.0 for voltage in piezos]), \
            "All piezo voltages must be approximately 30V (neutral): {}".format(piezos)

        audit_log = self.read_auditlog_file()
        auditlog_bias_before_match = self.find_str_in_audit_log_list(AUDITLOG_BIAS_BEFORE_REGEX,
                                                                     audit_log, use_regexp=True)
        initial_auditlog_bias = float(auditlog_bias_before_match.group(2))
        auditlog_final_bias_match = self.find_str_in_audit_log_list(AUDITLOG_BIAS_FINAL_REGEX,
                                                                    audit_log, use_regexp=True)
        final_auditlog_bias = float(auditlog_final_bias_match.group(2))

        assert initial_auditlog_bias == bias_list[0], (
                ASSERTION_ERROR + "Initial audit log bias {} different from console {}".format(initial_auditlog_bias,
                                                                                               bias_list[0]))
        assert final_auditlog_bias == bias_list[-1], (
                ASSERTION_ERROR + "Final audit log bias {} different from console {}".format(final_auditlog_bias,
                                                                                             bias_list[-1]))

        self.auditlog_checklist(AUDITLOG_ANTIPATTERNS, expected=False)

        # Set the ref meandiff after this warmup for any future bias setting
        _, _, meandiffs = self._retrieve_plaque_cal_mean_diff_bias(startup_log, findall=True)
        self.reference_meandiff = meandiffs[-1]

        self.logging.info(TEST_COMPLETE + "Spectrometer Startup Self Test Warmup")

    def test_spectro_self_test_api_warmup(self):
        """ Based on Manual Jama test cases V5P2-SSYSVRF-15074 and V5P2-SSYSVRF-15062 (now historical & superseded)
        * Verify that we don't move piezos when SPECTRO_SCAN_SELF_TEST API command is run.
        * Verify self test can pass after warm up that exits due to a negative ramp.

        Run the self test with spectrometer warm up taking place.
        """
        self.logging.info(TEST_START + "Spectrometer API Self Test Warmup Then Pass")

        self.recalibrate_target_bias(0.905)
        self.refresh_calibration_from_eeprom()

        self.enable_piezo_logging()
        self._run_spectro_st()
        self.disable_piezo_logging()

        bias_list = self._retrieve_all_biases(TestSpectroSelfTestWarmUp.st_log)

        assert WARMUP_MSG in TestSpectroSelfTestWarmUp.st_log, \
            "This test must enter warm up. Bias {}".format(bias_list[0])

        assert SPECTRO_ST_PASSED in TestSpectroSelfTestWarmUp.st_log, ASSERTION_ERROR + "Spectro self test failed, expected pass"

        self.check_piezos_stay_still(TestSpectroSelfTestWarmUp.st_log)

        self.logging.info(TEST_STEP + "Verify there was a (negative) non-positive ramp")
        bias_list = self._retrieve_all_biases(TestSpectroSelfTestWarmUp.st_log)
        penultimate_bias = bias_list[len(bias_list) - 2]
        final_bias = bias_list[len(bias_list) - 1]

        self.logging.info(TEST_STEP + "check non+ ramp.  Final bias: {}, Penultimate bias: {}".format(final_bias,
                                                                                                      penultimate_bias))
        assert final_bias <= penultimate_bias, \
            ASSERTION_ERROR + "Did not see non-positive ramp.  Last bias = {}, Penultimate bias = {}".format(
                final_bias, penultimate_bias)

        assert SPECTRO_BIAS_LOWER_LIMIT < final_bias < SPECTRO_BIAS_HIGHER_LIMIT

        self.logging.info("Log at end of API warmup test: {!s}".format(TestSpectroSelfTestWarmUp.st_log))
        self.logging.info(TEST_COMPLETE + "Spectrometer API Self Test Warmup Then Pass")

    def test_spectro_st_warm_up_duration(self):
        """ Test the warmup cycles take no more than 37s.  This comes from a longer first scan
        and then overall time < 9 minutes.
        Maximum warm up period 9-minutes ~ 540 s.
        Warm Up Idle Time = 533 s - 1st Scan 56 s - ( 13 scans * 26 s per scan)
        This gives a total idle time of 139 s so that: 139 + 56 + 13*26 = 533 s
        Spectrometer self test counter accounts for a ticking idle time and
        separates that idle time across the 13 scans. Giving 139000/13 = 10690 ms
        of "tick" idle time between each of the 13 scans
        """
        self.logging.info(TEST_START + "Spectrometer Self Test Warm Up Duration")
        self.logging.info("*** st_log: {}\n*** st_log end ***".format(TestSpectroSelfTestWarmUp.st_log))
        assert WARMUP_MSG in self.st_log, \
            "Instrument must enter warmup to proceed"

        warmup_lines = SPECTRO_LOG_REGEXP.findall(TestSpectroSelfTestWarmUp.st_log)
        self.logging.info("*** Warmup lines are: {}".format(warmup_lines))
        begin_end_times = self._get_timestamp_pairs(warmup_lines)

        assert len(begin_end_times) > 1, (ASSERTION_ERROR +
                                          "Not enough warm up cycles")
        last_begin = None
        for begin_time, end_time in begin_end_times:
            self.logging.info("Checking begin time: {!s}".format(begin_time))
            if last_begin:
                diff = begin_time - last_begin
                assert round(diff.total_seconds()) <= 37, \
                    "*** Assertion Error: Warm up cycle took more than 37s: {} to {}".format(last_begin, begin_time)
            last_begin = begin_time

        self.logging.info(TEST_COMPLETE + "Spectrometer Self Test Warm Up Duration")
