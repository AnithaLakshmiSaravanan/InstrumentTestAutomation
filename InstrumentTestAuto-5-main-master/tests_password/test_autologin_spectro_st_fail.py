from __future__ import absolute_import
from framework.application.constants import SPECTRO_ST_FAILED, SPECTRO_ST_STARTUP_FAIL
from framework.assay_general.constants import HOME_SCREEN_INDICATOR
from framework.config.ui_strings import UI_STRINGS
from framework.password.base_test_password import BaseTestPassword
from framework.test.base_constants import SPECTRO_STANDARD_CALIBRATION, SPECTRO_INDUCE_ERROR_CALIBRATION, USER_AUTOLOGIN


class TestAutoLoginSpectroFail(BaseTestPassword):

    def teardown(self):
        self.logging.info("Restore standard calibration teardown: {}".format(SPECTRO_STANDARD_CALIBRATION))
        self.set_spectro_calibration(SPECTRO_STANDARD_CALIBRATION)
        assert self.get_current_spectro_calibration() == SPECTRO_STANDARD_CALIBRATION, \
            "Could not restore standard calibration, rig may behave oddly"

    def test_autologin_spectro_self_test_failure(self):
        self.log_start("Check spectro self test failure on autologin mode", "Release-CI")

        self.toggle_autologin()

        assert "Release-CI" in self.uut_meta['software_version'], \
            "This test must run on Release CI as it uses POST"

        self.logging.info("Step: Set new config")
        self.set_spectro_calibration(SPECTRO_INDUCE_ERROR_CALIBRATION)
        confirm_calibration = self.get_current_spectro_calibration()
        self.logging.info("Current calibration: {}".format(confirm_calibration))
        assert confirm_calibration == SPECTRO_INDUCE_ERROR_CALIBRATION, \
            "New Calibration settings not read back correctly"

        self.logging.info("Step: Restart instrument and check POST fails with new settings")
        startup_log = self.restart_uut(sleep_after=0)

        assert SPECTRO_ST_FAILED in startup_log, "Spectro scan self test should have failed during power-on"
        assert SPECTRO_ST_STARTUP_FAIL in startup_log, "Spectro scan self test should be only reported self test fail"
        assert UI_STRINGS.MODAL_ERROR_115_GUI_FULL in startup_log, "Error 115 not shown on GUI as expected"

        output = self.wait_for_serial_output(HOME_SCREEN_INDICATOR, test_step=True)
        if USER_AUTOLOGIN not in startup_log:
            assert USER_AUTOLOGIN in output, "Could not find autologin log"

        # NB teardown needs to run

        self.log_complete()
