# -*- coding: utf-8 -*-
from __future__ import absolute_import
from parameterized import parameterized

from framework.assay_general.constants import LOGIN_SCREEN, GENERAL_USER_PWD
from framework.config.ui_strings import UI_STRINGS
from framework.password.base_test_password import BaseTestPassword
from framework.test.base_constants import USERNAME_USER, USERNAME_ADMIN, AUDIT_CHANGE_PASSWORD, AUDIT_ADMIN_LOGIN, \
    AUDIT_USER_LOGIN, AUDIT_FAIL_LOGIN, SYSTEM_POWER_OFF, TEST_START, TEST_COMPLETE, TEST_STEP


class TestChangePwdAudit(BaseTestPassword):
    def teardown(self):
        self.restore_default_passwords()
        self.restart_uut()

    @parameterized.expand(["Check factory reset sets passwords back to default & audit log entries",
                           "Check file format sets passwords back to default & clears audit log"
                           ])
    def test_change_pwd_audit(self, title):
        AUDIT_CHANGE_PASSWORD_USER = "{} {}".format(AUDIT_CHANGE_PASSWORD, USERNAME_USER)
        AUDIT_CHANGE_PASSWORD_ADMIN = "{} {}".format(AUDIT_CHANGE_PASSWORD, USERNAME_ADMIN)
        FAC_RST = "factory reset"

        self.logging.info(TEST_START + title)

        if FAC_RST in title:
            new_user_pwd = u''.join(self.po.keyboard.data_entry.key_maps["euro_kb_lower"]) + u'1234'
            new_admin_pwd = ''.join(self.po.keyboard.data_entry.key_maps["latin_kb_lower"]) + ",?!'"
        else:
            new_user_pwd = u''.join(self.po.keyboard.data_entry.key_maps["numeric_kb"]) + u'ABCD'
            new_admin_pwd = u''.join(self.po.keyboard.data_entry.key_maps["latin_kb_upper"]) + u'äøüÆ'
        self.change_builtin_password(USERNAME_USER, new_user_pwd)
        self.change_builtin_password(USERNAME_ADMIN, new_admin_pwd)

        self.logging.info(TEST_STEP + "Log in with new user password")
        self.do_login(new_user_pwd)
        self.touch_ui_object(self.po.home_screen.logout_button)
        self.wait_for_serial_output(LOGIN_SCREEN, test_step=True)

        self.logging.info(TEST_STEP + "Log in with new admin password")
        self.do_login(new_admin_pwd)
        self.touch_ui_object(self.po.home_screen.logout_button)
        self.wait_for_serial_output(LOGIN_SCREEN, test_step=True)

        self.logging.info(TEST_STEP + "Check audit log")
        AUDITLOG_PW_CHECKS = [
            (AUDIT_CHANGE_PASSWORD_USER, "Password change for general user incorrectly recorded in audit log"),
            (AUDIT_CHANGE_PASSWORD_ADMIN, "Admin password change incorrectly recorded in audit log")
        ]
        AUDITLOG_LOGIN_CHECKS = [
            (AUDIT_ADMIN_LOGIN, "Did not find admin login in audit log"),
            (AUDIT_USER_LOGIN, "Did not find user login in audit log")
        ]
        self.auditlog_checklist(AUDITLOG_PW_CHECKS + AUDITLOG_LOGIN_CHECKS)

        if FAC_RST in title:
            self.factory_reset()
        else:
            self.wait_for_serial_output(wait_for_value=SYSTEM_POWER_OFF, wrapped_command="FILE FORMAT")
            self.sleep(10)
            self.power_on_uut()

        self.logging.info(TEST_STEP + "Attempt log in with new passwords after reset/format. Expecting fail")
        self.do_login(new_user_pwd, expected_msg=UI_STRINGS.INVALID_PASSWORD)
        self.sleep(11)
        self.do_login(new_admin_pwd, expected_msg=UI_STRINGS.INVALID_PASSWORD),
        self.sleep(11)

        self.logging.info(TEST_STEP + "Attempt log in with default passwords after reset/format. Expecting success")
        self.do_login_admin()
        self.touch_ui_object(self.po.home_screen.logout_button)
        self.wait_for_serial_output(LOGIN_SCREEN, test_step=True)
        self.do_login(GENERAL_USER_PWD)
        self.touch_ui_object(self.po.home_screen.logout_button)
        self.wait_for_serial_output(LOGIN_SCREEN, test_step=True)

        self.logging.info(TEST_STEP + "Check audit log after reset, failed & successful logins present")
        AUDITLOG_LOGIN_CHECKS.append((AUDIT_FAIL_LOGIN, "Did not find failed login in audit log"))
        self.auditlog_checklist(AUDITLOG_LOGIN_CHECKS)

        if FAC_RST in title:
            self.auditlog_checklist(AUDITLOG_PW_CHECKS)  # Password change events still present if factory reset
        else:
            self.logging.info(TEST_STEP + "Check audit log after file format, should have been cleared")
            self.auditlog_checklist(AUDITLOG_PW_CHECKS, expected=False)

        self.logging.info(TEST_COMPLETE + title)
