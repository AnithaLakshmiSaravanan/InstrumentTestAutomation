from __future__ import absolute_import
import re

import numpy

from framework.application.application import spectro_scan_self_tst
from framework.application.constants import SPECTRO_ST_COMPLETED, SPECTRO_ST_FAILED, SPECTRO_ST_PASSED, \
    SPECTRO_ST_STARTUP_FAIL, SPECTRO_ST_RESULT_ERROR, SPECTRO_ST_RESULT_PASS, ALL_ST_STARTUP_PASS
from framework.config.ui_strings import UI_STRINGS
from framework.immuno.base_test_immuno import BaseTestImmuno
from framework.test.base_constants import SPECTRO_STANDARD_CALIBRATION, SPECTRO_INDUCE_ERROR_CALIBRATION

MEAN_DIFF_DECIMAL_PLACES = 4


class TestSpectroSelfTestFailure(BaseTestImmuno):

    @classmethod
    def setup_class(cls, **kwargs):
        super(TestSpectroSelfTestFailure, cls).setup_class(*kwargs)

    @classmethod
    def teardown_class(cls, **kwargs):
        super(TestSpectroSelfTestFailure, cls).teardown_class(*kwargs)

    def setup(self):
        pass  # The normal setup procedure will be run for every test

    def teardown(self):
        self.logging.info("Restore standard calibration teardown: {}".format(SPECTRO_STANDARD_CALIBRATION))
        self.set_spectro_calibration(SPECTRO_STANDARD_CALIBRATION)
        assert self.get_current_spectro_calibration() == SPECTRO_STANDARD_CALIBRATION, \
            "Could not restore standard calibration, rig may behave oddly"

    def _run_spectro_st_return_mean_diff_and_log(self):
        SPECTRO_ST_TIMEOUT = 70

        MEAN_DIFF_PATTERN = r"(?<=SpectroST: MeanDiff: )([\d.]*)"

        self.disable_led_check()

        cmd_spectro_self_test = spectro_scan_self_tst()
        output = self.wait_for_serial_output(SPECTRO_ST_COMPLETED, timeout=SPECTRO_ST_TIMEOUT,
                                             wrapped_command=cmd_spectro_self_test)

        match = re.search(MEAN_DIFF_PATTERN, output)
        mean_diff = str(match.group())

        return round(float(mean_diff), MEAN_DIFF_DECIMAL_PLACES), output

    def test_spectro_self_test_failure(self):
        """ Manual Jama test case V5P2-SSYSVRF-6498 (now obsolete)
        """

        self.logging.info("*** Test Start: Spectrometer Self Test Failure")

        assert "Release-CI" in self.uut_meta['software_version'], \
            "This test must run on Release CI as it uses POST"

        # Make the saved calibration values be the standard ones
        self.logging.info("Standard calibration: {}".format(SPECTRO_STANDARD_CALIBRATION))

        plaque_cal = int(self.get_optical_cal_value("plaqueCalibrationValue"))
        self.logging.info("Plaque cal value: {!s}".format(plaque_cal))

        self.logging.info("Step: Set new config")

        self.set_spectro_calibration(SPECTRO_INDUCE_ERROR_CALIBRATION)
        self.logging.info("New calibration: {}".format(SPECTRO_INDUCE_ERROR_CALIBRATION))

        confirm_calibration = self.get_current_spectro_calibration()
        self.logging.info("Current calibration: {}".format(confirm_calibration))
        assert confirm_calibration == SPECTRO_INDUCE_ERROR_CALIBRATION, \
            "New Calibration settings not read back correctly"

        self.logging.info("Step: Run plaque scan API with new config")

        meandiff, output = self._run_spectro_st_return_mean_diff_and_log()
        self.logging.info("Meandiff: {} Plaque cal: {}".format(meandiff, plaque_cal))
        # Use numpy.allclose to compare values with relative tolerance (rtol)
        assert not numpy.allclose([plaque_cal], [meandiff], rtol=SPECTRO_INDUCE_ERROR_CALIBRATION["TOLERANCE"]), \
            "Mean diff unexpectedly within range"

        assert SPECTRO_ST_FAILED in output, "Spectro scan self test should have failed"

        assert SPECTRO_ST_RESULT_ERROR in output, "Spectro scan self test should have result 0, error 1312"

        self.logging.info("Step: Restart instrument and check POST fails with new settings")
        # Power cycle and check for actual power on self test giving same result
        output = self.restart_uut()

        assert SPECTRO_ST_FAILED in output, "Spectro scan self test should have failed during power-on"

        assert SPECTRO_ST_STARTUP_FAIL in output, "Spectro scan self test should be only reported self test fail"

        assert UI_STRINGS.SELFTEST_ERROR_GUI in output, "Error 115 not shown on GUI as expected"

        self.logging.info("Step: check audit log for fail as per V5P2-SSYSVRF-6258")

        AUDITLOG_PATTERNS = [
            ("self test fail",
             "| ERROR_SPECTRO_ST_FAIL_BIAS_UNDER_LIMIT | SPECTRO_SCAN_SELF_TEST: Result: SPECTRO_ST_FAIL"),
            ("mean diff", r"INFO | SpectroST: MeanDiff: "),
            ("PlaqueCal", r"PlaqueCal: "),
            ("WarmUpTime", r"WarmUpTime: "),
            ("Bias", r"Bias: ")
        ]

        auditlog = self.read_auditlog_file()

        for message_name, message in AUDITLOG_PATTERNS:
            assert self.find_str_in_audit_log_list(message, auditlog), \
                "*** Assertion error: Spectro self test {} message not found in audit log".format(message_name)

        self.logging.info("Step: Restore standard config")

        self.set_spectro_calibration(SPECTRO_STANDARD_CALIBRATION)
        assert self.get_current_spectro_calibration() == SPECTRO_STANDARD_CALIBRATION, \
            "Could not restore original calibration, rig may behave oddly"

        # Sleep needed to allow some holdover startup stuff to complete
        self.sleep(15)

        self.logging.info("Step: Run plaque scan API with standard config")

        meandiff, output = self._run_spectro_st_return_mean_diff_and_log()
        assert SPECTRO_ST_PASSED in output, "Spectro scan self test should have passed"

        assert SPECTRO_ST_RESULT_PASS in output, "Spectro scan self test should have result 1, error 0"

        self.logging.info("Step: Restart instrument and check POST with standard settings passes")

        output = self.restart_uut()
        assert SPECTRO_ST_PASSED in output, "Spectro scan self test should have passed"

        assert ALL_ST_STARTUP_PASS in output, "All self tests should have passed"

        self.logging.info("*** Test Complete: Spectrometer Self Test Failure")
