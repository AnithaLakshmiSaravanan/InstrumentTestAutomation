from __future__ import absolute_import
from parameterized import parameterized

from framework.application.constants import ALL_ST_STARTUP_PASS
from framework.assay_general.base_test_general import BaseTestGeneral
from framework.assay_general.constants import DOOR_CLOSED_ACK, HOME_SCREEN_INDICATOR, \
    LOGIN_SCREEN
from framework.config.ui_strings import UI_STRINGS
from framework.password.base_test_password import BaseTestPassword
from framework.test.base_constants import FITLINXX_APP_UPDATE_REQUIRED
from framework.test.test import BaseTestCase, SDMMC_FORMAT_FAILURE


class TestStartupDoorOpen(BaseTestGeneral):

    @classmethod
    def setup_class(cls):
        super(TestStartupDoorOpen, cls).setup_class()
        assert "Release-CI" in cls.uut_meta['software_version'], \
            "This test must run on Release CI as it uses POST"

    @classmethod
    def teardown_class(cls, **kwargs):
        TestStartupDoorOpen().factory_reset()
        super(TestStartupDoorOpen, cls).teardown_class(format_sd=False)

    def open_and_close_door_check_st_restart(self):
        # Somewhat arbitrary which message we wait for. Other possibilities are:
        # WARN: HEATER_SELF_TEST START
        # WARN: SPECTRO_SCAN_SELF_TEST START etc
        SELFTEST_MESSAGE = "SPECTRO_SCAN_SELF_TEST START"
        self.wait_for_serial_output(SELFTEST_MESSAGE,
                                    timeout=100)
        self.logging.info("Self test has started, open the door")
        # Cannot check GUI response as no log message for it, will be covered manually in V5P2-SSYSVRF-15072
        output = self._open_the_door(wait_for="WARN: Self-Tests exiting: Door Opened", test_step=True)
        self.sleep(20)
        self.logging.info("Close door again")
        output += self._close_the_door(wait_for=DOOR_CLOSED_ACK, test_step=True)
        output += self.wait_for_serial_output("LOG: Self-Tests started ACK",
                                              timeout=100,
                                              test_step=True)
        self.logging.info("Self test has restarted")
        return output

    @parameterized.expand([
        ("Self-Test Is Cancelled When Door Is Opened & Restarted When Closed - Manual Login", False),
        ("Self-Test Is Cancelled When Door Is Opened & Restarted When Closed - Automatic Login", True)])
    def test_startup_door_open(self, purpose, do_auto_login):
        """ Manual Jama test case V5P2-SSYSVRF-15072 covers GUI now, there was also
            V5P2-SSYSVRF-15082 which was mostly a duplicate
        """
        self.logging.info("*** Test Start: " + purpose)

        startup_completed_string = LOGIN_SCREEN
        if do_auto_login:
            BaseTestPassword().toggle_autologin()
            startup_completed_string = HOME_SCREEN_INDICATOR

        # Custom power cycle:
        self.power_off_uut()
        self.sleep(15)
        self.power_on_uut(interrupt=self.open_and_close_door_check_st_restart)
        startup_log = BaseTestCase.wait_for_serial_output(
            startup_completed_string,
            timeout=150,
            error_condition=[UI_STRINGS.GENERAL_SELFTEST_ERROR_GUI,
                             SDMMC_FORMAT_FAILURE,
                             FITLINXX_APP_UPDATE_REQUIRED]
        )

        assert ALL_ST_STARTUP_PASS in startup_log, "Did not see all self tests passing"

        self.logging.info("*** Test Complete: " + purpose)
