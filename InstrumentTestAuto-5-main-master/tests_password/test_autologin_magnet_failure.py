from __future__ import absolute_import
from framework.assay_general.constants import HOME_SCREEN_INDICATOR
from framework.config.ui_strings import UI_STRINGS
from framework.password.base_test_password import BaseTestPassword
from framework.test.base_constants import USER_AUTOLOGIN
from tests_startup.test_magnet_failure import TestMagnetFailure


class TestAutoLoginMagnetFailure(BaseTestPassword):
    def setup(self):
        self.Magnet = TestMagnetFailure()

    def teardown(self):
        self.Magnet.force_recalibrate()

    def test_autologin_magnet_failure(self):
        self.log_start("Self-test failure when autologin enabled", 'Release-CI')

        self.Magnet.update_magnet_settings_to_fail()
        self.toggle_autologin()

        self.logging.info("Updated mag positions, restarting")
        startup_log = self.restart_uut(sleep_after=0)

        assert TestMagnetFailure.MAGNET_ST_FAILED in startup_log, "Magnet self test did not fail"
        assert UI_STRINGS.SELFTEST_ERROR_GUI in startup_log, "Self test fail alert not shown"

        output = self.wait_for_serial_output(HOME_SCREEN_INDICATOR, test_step=True)
        if USER_AUTOLOGIN not in startup_log:
            assert USER_AUTOLOGIN in output, "Could not find autologin log"

        self.logging.info("Confirming that testing is disabled in UI")
        self.Magnet.check_patient_and_qc_disabled()

        self.log_complete()
