from __future__ import absolute_import

from framework.config.ui_strings import UI_STRINGS
from framework.password.base_test_password import BaseTestPassword
from framework.test.base_constants import USERNAME_ADMIN, USERNAME_USER


class TestPwdChange(BaseTestPassword):

    def teardown(self):
        self.restore_default_passwords()

    def test_pwd_change(self):
        TEST_TITLE = "Change passwords"
        self.logging.info("*** Test Start: {}".format(TEST_TITLE))

        NEW_PASSWORDS = {
            USERNAME_ADMIN: "xXx",
            USERNAME_USER: "aaaBBBcccDDDeeeFFFgggHHHiiiJJJ",
        }
        for user, new_password in NEW_PASSWORDS.items():
            self.change_builtin_password(user, new_password)
            self.logging.info('Attempt new {} password login with last char missing'.format(user))
            one_short = new_password[:-1]
            log = self.do_login(one_short, expected_msg=UI_STRINGS.INCORRECT_PASSWORD)
            assert log, "Expected truncated password to fail"
            self.sleep(11)  # Wait for wrong pwd dialog to clear
            self.logging.info('Attempt new {} password login'.format(user))
            log = self.do_login(new_password)
            assert log, "Expected new {} password to succeed but did not".format(user)
            self.logging.info('New {} password login succeeded'.format(user))
            self.restore_default_passwords()
            self.touch_ui_object(self.po.home_screen.logout_button)

        self.logging.info("*** Test Completed: {}".format(TEST_TITLE))
