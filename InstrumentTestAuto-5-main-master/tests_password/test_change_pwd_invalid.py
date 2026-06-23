from __future__ import absolute_import
from framework.assay_general.constants import GENERAL_USER_PWD, MANUFACTURER_PWD, ADMIN_PWD
from framework.config.ui_strings import UI_STRINGS
from framework.password.base_test_password import BaseTestPassword
from framework.test.base_constants import USERNAME_ADMIN, USERNAME_USER


class TestPwdChangeInvalid(BaseTestPassword):

    def teardown(self):
        self.restore_default_passwords()
        self.restart_uut()

    def test_pwd_change_invalid(self):
        self.log_start("Change passwords to same as another user (invalid)")

        NEW_PASSWORDS = {
            USERNAME_ADMIN: [GENERAL_USER_PWD, MANUFACTURER_PWD],
            USERNAME_USER: [ADMIN_PWD, MANUFACTURER_PWD],
        }
        self.do_login_admin()
        for user, pwds in NEW_PASSWORDS.items():
            for pwd in pwds:
                self.pwd_change_with_error(user, pwd, expect_error=UI_STRINGS.INVALID_PASSWORD_DIFFERENT,
                                           assert_msg="Expected to be given invalid password dialog but did not",
                                           ok_button=self.po.settings_po.ok_button_invalid_password)

        self.log_complete()

    def test_pwd_change_mismatch(self):
        self.log_start("Change passwords but get confirmed pwd wrong")

        NEW_PASSWORDS = {
            USERNAME_ADMIN: {"xx": "x",
                             "@@@": "@@@@",
                             "a": "b",
                             "T3st": "t3ST",
                             "FK10lumdx2PB": "FK10LumDx2PB",
                             "FK10LumDx2PB": "FK10lumdx2PB",
                             },
            USERNAME_USER: {"####": "###",
                            "=-)": "=)",
                            "Sup3r": "sUP3R",
                            "sUP3R": "Sup3r",
                            },
        }
        self.do_login_admin()
        for user, pwds in NEW_PASSWORDS.items():
            for pwd, confirm_pwd in pwds.items():
                self.pwd_change_with_error(user, pwd,
                                           expect_error=UI_STRINGS.PASSWORDS_DO_NOT_MATCH,
                                           assert_msg="Expected to be given unmatched confirmation dialog but did not",
                                           confirm_password=confirm_pwd,
                                           ok_button=self.po.settings_po.ok_button_confirmation_incorrect
                                           )

        self.log_complete()

    def test_pwd_change_invalid_after_change(self):
        self.log_start("Change passwords to same as another user (invalid), after changing")

        new_admin_pwd = "ADMN"
        new_user_pwd = "usr"
        self.change_builtin_pwds(new_admin_pwd, new_user_pwd)

        NEW_PASSWORDS = {
            USERNAME_ADMIN: [new_user_pwd],
            USERNAME_USER: [new_admin_pwd],
        }
        for user, pwds in NEW_PASSWORDS.items():
            for pwd in pwds:
                self.pwd_change_with_error(user, pwd,
                                           expect_error=UI_STRINGS.INVALID_PASSWORD_DIFFERENT,
                                           assert_msg="Expected to be given invalid password dialog but did not",
                                           ok_button=self.po.settings_po.ok_button_invalid_password,
                                           admin_password=new_admin_pwd
                                           )

        self.log_complete()

    def test_pwd_change_mismatch_after_change(self):
        self.log_start("Change passwords but get confirmed pwd wrong, after changing")

        new_admin_pwd = "ADMN"
        new_user_pwd = "usr"
        self.change_builtin_pwds(new_admin_pwd, new_user_pwd)

        NEW_PASSWORDS = {
            USERNAME_ADMIN: {"usr": "USR",
                             "USR": "usr",
                             },
            USERNAME_USER: {"ADMN": "admn",
                            "admn": "ADMN",
                            },
        }
        for user, pwds in NEW_PASSWORDS.items():
            for pwd, confirm_pwd in pwds.items():
                self.pwd_change_with_error(user, pwd,
                                           expect_error=UI_STRINGS.PASSWORDS_DO_NOT_MATCH,
                                           assert_msg="Expected to be given unmatched confirmation dialog but did not",
                                           confirm_password=confirm_pwd,
                                           ok_button=self.po.settings_po.ok_button_confirmation_incorrect,
                                           admin_password=new_admin_pwd
                                           )

        self.log_complete()
