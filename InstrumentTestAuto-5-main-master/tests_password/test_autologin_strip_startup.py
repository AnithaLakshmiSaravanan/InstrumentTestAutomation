from __future__ import absolute_import

from framework.application.constants import ALL_ST_STARTUP_PASS
from framework.assay_general.constants import DOOR_CLOSED_ACK, HOME_SCREEN_INDICATOR, \
    INSERT_STRIP_SCREEN
from framework.config.ui_strings import UI_STRINGS
from framework.page_objects.errors import ok_button_error007
from framework.password.base_test_password import BaseTestPassword
from framework.test.test import BaseTestCase, SDMMC_FORMAT_FAILURE, FITLINXX_APP_UPDATE_REQUIRED


class TestAutoLoginStartupStripIn(BaseTestPassword):
    @classmethod
    def setup_class(cls, **kwargs):
        super(TestAutoLoginStartupStripIn, cls).setup_class()
        cls.logging.info("*** TestAutoLoginStartupStripIn setup_class: Toggle on Auto Login")
        assert "Release-CI" in cls.uut_meta['software_version'], \
            "*** This test must run on Release CI as it uses POST"
        TestAutoLoginStartupStripIn().toggle_autologin()

    def insert_strip_then_remove_check_st_restart(self):
        self._insert_a_strip(UI_STRINGS.MODAL_ERROR_007_GUI)
        output = ok_button_error007.touch(wait_for=INSERT_STRIP_SCREEN, timeout=30)
        output += self._open_the_door(wait_for="XMSG_DOOR_OPENED", test_step=True)
        output += self._remove_a_strip()
        output += self._close_the_door(wait_for=DOOR_CLOSED_ACK, test_step=True)
        output += self.wait_for_serial_output("LOG: Self-Tests started ACK",
                                              timeout=100,
                                              test_step=True)

        return output

    def test_autologin_startup_strip_inserted(self):
        purpose = "V5P2-SSYSVRF-16429 Verify error is displayed when strip is inserted during instrument initialisation"
        self.logging.info("*** Test Start: " + purpose)

        self.power_off_uut()
        self.sleep(15)

        self.power_on_uut(interrupt=self.insert_strip_then_remove_check_st_restart)

        startup_log = BaseTestCase.wait_for_serial_output(
            HOME_SCREEN_INDICATOR,
            timeout=150,
            error_condition=[UI_STRINGS.GENERAL_SELFTEST_ERROR_GUI,
                             SDMMC_FORMAT_FAILURE,
                             FITLINXX_APP_UPDATE_REQUIRED])

        assert ALL_ST_STARTUP_PASS in startup_log, "*** Assert Error: Not all self tests pass"

        self.logging.info("*** Test Complete: " + purpose)
