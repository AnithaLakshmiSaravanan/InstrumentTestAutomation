from __future__ import absolute_import
from framework.assay_general.constants import GENERAL_USER_PWD, \
    HOME_SCREEN_INDICATOR, MANUFACTURER_PWD, ADMIN_PWD, LOGIN_SCREEN
from framework.config.ui_strings import UI_STRINGS
from framework.password.base_test_password import BaseTestPassword
from framework.test.base_constants import USERNAME_USER, USERNAME_ADMIN


class TestPwdChangeAdminConfirm(BaseTestPassword):

    def setup(self):
        self.back_on_login = False

    def teardown(self):
        self.restore_default_passwords()
        if not self.back_on_login:
            self.restart_uut()

    def test_pwd_change_wrong_admin_confirm(self):
        TEST_TITLE = "Error alert when attempt to access change pwd but get the re-auth pwd wrong"
        self.logging.info("*** Test Start: {}".format(TEST_TITLE))

        self.do_login_admin()
        for user in [USERNAME_USER, USERNAME_ADMIN]:
            self.navigate_to_change_password(user, admin_password=GENERAL_USER_PWD, login_before=False)
            self.wait_for_serial_output(UI_STRINGS.INVALID_CREDENTIALS, test_step=True)
            self.touch_ui_object(self.po.settings_po.ok_button_invalid_creds)
            self.enter_confirmatory_admin_password(MANUFACTURER_PWD)
            self.wait_for_serial_output(UI_STRINGS.INVALID_CREDENTIALS, test_step=True)
            self.touch_ui_object(self.po.settings_po.ok_button_invalid_creds)
            self.enter_confirmatory_admin_password("sUP3R")
            self.wait_for_serial_output(UI_STRINGS.INVALID_CREDENTIALS, test_step=True)
            self.touch_ui_object(self.po.settings_po.ok_button_invalid_creds)

            self.touch_ui_object(self.po.settings_po.back_button)
            self.touch_ui_object(self.po.settings_po.back_button)
            self.touch_ui_object(self.po.settings_po.home_button)
            self.wait_for_serial_output(HOME_SCREEN_INDICATOR, test_step=True)

        self.touch_ui_object(self.po.home_screen.logout_button)
        self.wait_for_serial_output(LOGIN_SCREEN, test_step=True)
        self.back_on_login = True

        self.logging.info("*** Test Completed: {}".format(TEST_TITLE))

    def test_pwd_change_with_changed_admin(self):
        TEST_TITLE = "Change admin pwd, then change passwords again"
        self.logging.info("*** Test Start: {}".format(TEST_TITLE))

        new_admin = "/,?!'"
        self.change_builtin_password(USERNAME_ADMIN, new_admin)

        self.do_login(new_admin)
        self.logging.info("Attempt to use old admin pwd to change pwds")
        self.navigate_to_change_password(USERNAME_USER, admin_password=ADMIN_PWD, login_before=False)
        self.wait_for_serial_output(UI_STRINGS.INVALID_CREDENTIALS, test_step=True)
        self.touch_ui_object(self.po.settings_po.ok_button_invalid_creds)
        self.logging.info("Now try new admin pwd to change pwds")
        self.enter_confirmatory_admin_password(new_admin)
        self.wait_for_serial_output("Operator log in successful")

        self.logging.info("*** Test Completed: {}".format(TEST_TITLE))

    def test_pwd_change_dont_substitute(self):
        TEST_TITLE = "Change admin pwd, then check we dont do PRAC-like substitutions"
        self.logging.info("*** Test Start: {}".format(TEST_TITLE))

        new_admin = "Room101"
        self.change_builtin_password(USERNAME_ADMIN, new_admin)
        sub_admins = ["RoomI0I", "Room1O1", "room101", "roomIOI"]

        self.do_login(new_admin)
        self.navigate_to_change_password(USERNAME_USER, admin_password=ADMIN_PWD, login_before=False)
        self.wait_for_serial_output(UI_STRINGS.INVALID_CREDENTIALS, test_step=True)
        self.touch_ui_object(self.po.settings_po.ok_button_invalid_creds)
        for sub_admin in sub_admins:
            self.enter_confirmatory_admin_password(sub_admin)
            self.wait_for_serial_output(UI_STRINGS.INVALID_CREDENTIALS, test_step=True)
            self.touch_ui_object(self.po.settings_po.ok_button_invalid_creds)

        self.touch_ui_object(self.po.settings_po.back_button)
        self.touch_ui_object(self.po.settings_po.back_button)
        self.touch_ui_object(self.po.settings_po.home_button)
        self.touch_ui_object(self.po.home_screen.logout_button)
        self.wait_for_serial_output(LOGIN_SCREEN, test_step=True)
        self.back_on_login = True

        self.logging.info("*** Test Completed: {}".format(TEST_TITLE))
