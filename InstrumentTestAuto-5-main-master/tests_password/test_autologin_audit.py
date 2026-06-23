from __future__ import absolute_import

from framework.assay_general.constants import HOME_SCREEN_INDICATOR, SCREEN_LOGIN_2_INDICATOR, ADMIN_PWD
from framework.config.ui_strings import UI_STRINGS
from framework.password.base_test_password import BaseTestPassword
from framework.test.base_constants import (AUDIT_ADMIN_LOGIN,
                                           ACCESS_CONTROL_SCREEN, AUDIT_AUTOLOGIN_ENABLE,
                                           AUDIT_AUTOLOGIN_DISABLE, AUDIT_USER_AUTOLOGIN, AUDIT_FAIL_ACCESS_AUTH)


class TestAutoLoginAudit(BaseTestPassword):

    def test_autologin_audit(self):
        self.log_start("Audit logging in autologin mode")

        self.do_login_admin()
        self.navigate_to_access_control(do_admin_login=False,
                                        admin_password=None,
                                        language_option=True,)

        self.logging.info("Enter wrong password going to Access Control")
        self.enter_confirmatory_admin_password("Fail")
        self.wait_for_serial_output(UI_STRINGS.INVALID_CREDENTIALS, test_step=True)
        self.touch_ui_object(self.po.settings_po.ok_button_invalid_creds)

        self.logging.info("Turn on auto login")
        self.enter_confirmatory_admin_password()
        self.wait_for_serial_output(ACCESS_CONTROL_SCREEN, test_step=True)
        self.toggle_access_control_toggle(self.po.settings_po.access_control_builtin_auto_login_toggle)
        self.touch_ui_object(self.po.settings_po.home_button)
        self.wait_for_serial_output(HOME_SCREEN_INDICATOR, test_step=True)

        self.logging.info("Log out and confirm autologin")
        self.touch_ui_object(self.po.home_screen.logout_button)
        self.wait_for_serial_output(HOME_SCREEN_INDICATOR, test_step=True)

        self.logging.info("Admin login and disable autologin")
        self.touch_ui_object(self.po.home_screen.administrator_login_button)
        self.wait_for_serial_output(SCREEN_LOGIN_2_INDICATOR, test_step=True)
        self.text_entry(ADMIN_PWD, start_upper=False)
        self.logging.info('PASSWORD ENTERED')
        self.touch_ui_object(self.po.keyboard.login,
                             wait_for=HOME_SCREEN_INDICATOR, timeout=10)
        self.toggle_autologin(do_admin_login=False)

        self.logging.info("Check audit log")
        auditlog_checks = (
            (AUDIT_USER_AUTOLOGIN, "Did not find general user login in audit log"),
            (AUDIT_ADMIN_LOGIN, "Did not find admin user login in audit log"),
            (AUDIT_FAIL_ACCESS_AUTH, "Did not find authentication fail in audit log"),
            (AUDIT_AUTOLOGIN_ENABLE, "Did not find Auto Login enablement in audit log"),
            (AUDIT_AUTOLOGIN_DISABLE, "Did not find Auto Login disablement in audit log"),
        )
        self.auditlog_checklist(auditlog_checks)

        self.log_complete()
