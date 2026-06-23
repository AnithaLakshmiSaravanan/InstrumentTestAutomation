from __future__ import absolute_import

from framework.assay_general.constants import QC_MENU_SCREEN, PATIENT_DETAIL_SCREEN, QC_SELECTION_SCREEN
from framework.config.ui_strings import UI_STRINGS
from tests_magnet.base_test_magnet import BaseTestMagnet


class TestMagnetFailure(BaseTestMagnet):
    REGEXP_MAG_PAYLOAD = r"STATUS:OK_STATUS, PAYLOAD:{[A-Z]:= (\d+)}"
    NEW_MAGNET_HOME    = 100000
    NEW_MAGNET_ENGAGED = 118400
    MAGNET_ST_FAILED = "WARN: Self-Tests results: OHCT 0, PIEZO 1, SPECTRO 0 , MAGNET 2, HEATER 0"
    startup_log = ""

    @classmethod
    def setup_class(cls, **kwargs):
        cls.startup_log = super(TestMagnetFailure, cls).setup_class()

    def teardown(self):
        self.force_recalibrate()

    def expect_touch_to_fail(self, ui_object, wait_for):
        result = self.touch_ui_object(ui_object, timeout=5, wait_for=wait_for)
        assert result is False, "Expected UI touch to fail"

    def update_magnet_settings_to_fail(self):
        #  Magnet commands: P argument gets current position
        original_maghome_p = self.magnet_get_home()
        original_mageng_p = self.magnet_get_engaged()
        self.logging.info("Original home: {}, Original engaged: {}".format(original_maghome_p, original_mageng_p))

        # Magnet commands: S argument sets
        self.magnet_set_home(self.NEW_MAGNET_HOME)

        updated_maghome_g = self.magnet_get_home()
        assert updated_maghome_g == self.NEW_MAGNET_HOME, "Unable to update magnet home position"

        self.magnet_set_engaged(self.NEW_MAGNET_ENGAGED)

        # Magnet commands: G argument gets stored values
        updated_mageng_g = self.magnet_get_engaged()
        assert updated_mageng_g == self.NEW_MAGNET_ENGAGED, "Unable to update magnet engaged position"

    def check_patient_and_qc_disabled(self):
        self.expect_touch_to_fail(self.po.home_screen.patient_test_button, PATIENT_DETAIL_SCREEN)
        self.touch_ui_object(self.po.home_screen.quality_control_button, wait_for=QC_MENU_SCREEN)
        self.expect_touch_to_fail(self.po.quality_control.qc_test, QC_SELECTION_SCREEN)

    def test_magnet_failure(self):
        """
            Automated version of manual test V5P2-SSYSVRF-6437
            For details on the magnet commands and arguments, check section 6.12 (Magnet Control Commands)
            of the API document S-RD-DOUT-00224
        """
        self.log_start("Magnet ST failure", "Release-CI")

        self.update_magnet_settings_to_fail()

        self.logging.info("Updated mag positions, restarting")
        startup_log = self.restart_uut()

        assert self.MAGNET_ST_FAILED in startup_log, "Magnet self test did not fail"
        assert UI_STRINGS.SELFTEST_ERROR_GUI in startup_log, "Self test fail alert not shown"

        self.logging.info("Confirming that testing is disabled in UI")
        self.do_login_user()
        self.check_patient_and_qc_disabled()

        self.log_complete()
