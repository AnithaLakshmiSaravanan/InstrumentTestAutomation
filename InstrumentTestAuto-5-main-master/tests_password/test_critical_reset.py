"""
On the Login screen, select Forgotten Password, no crit access
Turn on crit access
Log out, forgotten pwd
Log in as crit access
Log out
Check audit log for crit access login
Factory reset
Select forgot password
cannot do Crit Access login
"""
from __future__ import absolute_import
from framework.assay_general.constants import LOGIN_SCREEN
from framework.password.base_test_password import BaseTestPassword
from framework.test.base_constants import TEST_START, TEST_COMPLETE


class TestCriticalAccessReset(BaseTestPassword):

    def check_critical_access_is_off(self):
        """
        Checks if we can do critical access login
        @return: None, assertion fail if fails
        """
        assert not self.do_login_critical_access(), "Unexpectedly able to log in as Critical Access"

    def test_critical_access_reset(self):
        title = "Check audit log for Critical Access login, then factory reset and check we cannot use it any more"
        self.logging.info(TEST_START + title)

        self.check_critical_access_is_off()
        self.touch_ui_object(self.po.login.cancel_button_fpwd)

        self.logging.info("Turn on critical access")
        self.toggle_critical_access()
        self.touch_ui_object(self.po.settings_po.home_button)
        self.touch_ui_object(self.po.home_screen.logout_button)
        self.wait_for_serial_output(LOGIN_SCREEN, test_step=True)

        self.logging.info("Login as critical access")
        self.do_login_critical_access()

        self.auditlog_checklist([
            ("INFO | Critical Test Access set to enabled", "Expected critical access enabled in audit log"),
            ("Operator: logged in as Critical Test Access", "Expected critical access login in audit log"),
        ])

        self.factory_reset()

        self.logging.info("Check factory reset has disabled critical access")
        self.check_critical_access_is_off()

        self.logging.info(TEST_COMPLETE + title)
