from __future__ import absolute_import

from framework.config.ui_strings import UI_STRINGS
from framework.assay_general.constants import LOGIN_SCREEN, QC_STATUS_SCREEN
from framework.eeprom.base_test_eeprom import BaseTestEeprom
from framework.password.base_test_password import BaseTestPassword
from framework.test.base_constants import TEST_STEP
from tests_qc_policy.qc_policy_utils import QCPolicyManagementUtil

LOW_BIAS_TARGET = 0.8

class TestCriticalAccessTestsDisabled(BaseTestEeprom, BaseTestPassword, QCPolicyManagementUtil):

    def test_critical_access_tests_disabled(self):
        self.log_start("With critical access enabled, ensure that bad bias disables testing",
                       required_build_type="Release-CI")

        self.logging.info("Turn on critical access and pooled tests")
        self.toggle_critical_access()
        self.touch_ui_object(self.po.settings_po.home_button)
        self._enable_pooled_test_in_settings()
        self.touch_ui_object(self.po.home_screen.logout_button)
        self.wait_for_serial_output(LOGIN_SCREEN, test_step=True)

        self.logging.info("Enable QC Policy after settings as it changes menus")
        self.settings_add_default()

        self.recalibrate_target_bias(LOW_BIAS_TARGET)
        self.get_new_bias_from_restart()
        restart_log = self.restart_log

        assert UI_STRINGS.SELFTEST_ERROR_GUI in restart_log, "Expected self test error due to low bias"
        assert ", SPECTRO 2" in restart_log, "Expected spectrometer self test to fail"
        self.logging.info("Login as critical access")
        self.do_login_critical_access()
        self.logging.info(TEST_STEP + "Check that patient, pooled and QC tests are disabled")
        assert not self._select_patient_test_from_home_screen(), "Expected patient test to be disabled"
        assert not self._select_pooled_test_from_home_screen(), "Expected pooled test to be disabled"
        assert not self._select_qc_test_from_home_screen(), "Expected QC test to be disabled"
        # Also, check we cannot access QC status
        assert not self.touch_ui_object(self.po.quality_control.qc_status_if_policy_set,
                                        wait_for=QC_STATUS_SCREEN), \
            "Expected QC Status screen to be disabled"

        self.log_complete()
