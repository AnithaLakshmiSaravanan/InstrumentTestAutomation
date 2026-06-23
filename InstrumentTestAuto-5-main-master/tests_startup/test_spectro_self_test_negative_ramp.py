from __future__ import absolute_import

from framework.config.ui_strings import UI_STRINGS
from framework.eeprom.base_test_eeprom import BaseTestEeprom
from framework.test.base_constants import TEST_STEP, NEGATIVE_RAMP_FAIL

LOW_BIAS_TARGET = 0.855

class TestSpectroSelfTestNegativeRamp(BaseTestEeprom):

    def set_low_bias_and_restart(self, bias_target, retry=True):
        self.recalibrate_target_bias(bias_target)

        restart_log = self.restart_uut()
        _, meandiff, bias = self._retrieve_plaque_cal_mean_diff_bias(restart_log)
        if bias < 0.85 and retry:
            # Given bias naturally has variation, check that we set it OK
            # Retry if we were too low to even enter warmup
            self.reference_meandiff = meandiff
            return self.set_low_bias_and_restart(bias_target, retry=False)
        else:
            return restart_log

    def test_spectro_self_test_negative_ramp(self):
        self.log_start("Check for warmup aborting on negative ramp",
                       required_build_type="Release-CI")

        restart_log = self.set_low_bias_and_restart(LOW_BIAS_TARGET)
        assert UI_STRINGS.SELFTEST_ERROR_GUI in restart_log, "Expected self test error due to low bias"
        assert ", SPECTRO 2" in restart_log, "Expected spectrometer self test to fail"
        assert NEGATIVE_RAMP_FAIL in restart_log, "Expected bias under limit failure"

        _, meandiffs, biases = self._retrieve_plaque_cal_mean_diff_bias(restart_log, findall=True)
        self.logging.info("Biases: {}\nMeandiffs: {}".format(biases, meandiffs))
        assert len(biases)>1, "Only had a single bias reading, Instrument failed to do warmup"
        assert biases[-2] >= biases[-1], "Expected negative ramp on last bias"

        self.do_login_admin()
        self.logging.info(TEST_STEP + "Check that patient and QC tests are disabled")
        assert not self._select_patient_test_from_home_screen(), "Expected patient test to be disabled"
        assert not self._select_qc_test_from_home_screen(), "Expected QC test to be disabled"

        self.auditlog_checklist(['ERROR_SPECTRO_ST_FAIL_BIAS_UNDER_LIMIT'])

        self.log_complete()
