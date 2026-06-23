"""
Precondition - test only user on
Log in as test only
Perform a patient test
log out
log in as admin
turn off test only user
verify patient test is visible in history
Verify can't log in as test only again.
"""
from __future__ import absolute_import
from framework.assay_general.TR_List import TestResultList
from framework.assay_general.constants import LOGIN_SCREEN
from framework.config.ui_strings import UI_STRINGS
from framework.immuno.base_test_immuno import ERROR_IMMUNO_PROCESSING
from framework.password.base_test_password import BaseTestPassword

# Which lot file used here doesn't really matter as long as we get a result
LOT_FILE = "dry_lcfs/successive_loops_file1.bin"


class TestCriticalAccessDisable(BaseTestPassword):

    def test_critical_access_disable(self):
        title = "Run test as Critical Access, then disable it and check we cannot use it any more"
        self.logging.info("*** Test Start: {}".format(title))

        self.logging.info("Turn on critical access")
        self.toggle_critical_access()
        self.touch_ui_object(self.po.settings_po.home_button)
        self.touch_ui_object(self.po.home_screen.logout_button)
        self.wait_for_serial_output(LOGIN_SCREEN, test_step=True)

        self.logging.info("Login as critical access")
        self.do_login_critical_access()

        self.logging.info("Run patient test as Critical Access")
        assert self.execute_dry_lcf(
            log_in=False,
            scan_lot_file=True,
            lot_file=LOT_FILE,
            error_condition=ERROR_IMMUNO_PROCESSING,
            assay="CRP",
            sample_type="PLASMA",
            script_timeout=150
        ), "Result not generated"

        self.touch_ui_object(self.po.home_screen.logout_button)
        self.wait_for_serial_output(LOGIN_SCREEN, test_step=True)

        self.logging.info("Turn off critical access")
        self.toggle_critical_access()
        self.touch_ui_object(self.po.settings_po.home_button)

        self.logging.info("Check result history (GUI check in V5P2-SSYSVRF-16369)")
        assert TestResultList().get_last_result().user_name == UI_STRINGS.USER_CRITICAL_ACCESS, \
            "Test record should record Critical Access user"

        self.touch_ui_object(self.po.home_screen.logout_button)
        self.wait_for_serial_output(LOGIN_SCREEN, test_step=True)

        self.logging.info("Attempt login as Critical Access")
        assert not self.do_login_critical_access(), "Expected Critical Access login to fail"

        self.logging.info("*** Test Completed: {}".format(title))
