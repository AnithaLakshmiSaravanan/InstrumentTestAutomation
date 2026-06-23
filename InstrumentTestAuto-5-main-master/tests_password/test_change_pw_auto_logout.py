from __future__ import absolute_import
from framework.assay_general.constants import LOGIN_SCREEN, ADMIN_PWD, GENERAL_USER_PWD
from framework.password.base_test_password import BaseTestPassword
from framework.test.base_constants import USERNAME_ADMIN, USERNAME_USER


class TestChangePasswordAutoLogout(BaseTestPassword):

    def test_change_pw_auto_logout(self):
        """
        Jama: V5P2-SSYSVRF-1644
        Test case to verify password is not changed if auto logout occurs on confirm new password modal (ALERT 039).
        This is done for built-in admin and built-in general user password change.
        Test case can be run on any build variant and a lightweight rig.
        """
        LOGOUT_MINUTES = 2
        TITLE = "Password is not changed if auto logout occurs on confirm new password modal (ALERT 039)"
        USERS = {USERNAME_ADMIN: ADMIN_PWD,
                 USERNAME_USER: GENERAL_USER_PWD}
        self.logging.info("*** Test Start: {}".format(TITLE))

        # Langauge option is removed from settings screen when auto logout is changed
        self.set_autologout_time(LOGOUT_MINUTES)

        for username, pwd in USERS.items():
            self.navigate_to_change_password(username, language_option=False)
            self.enter_new_password_and_confirm("p", proceed=False)

            self.logging.info("Wait for auto logout")
            self.wait_for_serial_output(LOGIN_SCREEN, test_step=True, timeout=(LOGOUT_MINUTES * 60) + 10)

            self.logging.info("Check we can log in with default password")
            log = self.do_login(pwd)
            assert log, "*** Assertion Error: {!s} login failed with the default password".format(username)

            self.logging.info("Log out")
            logout_log = self.touch_ui_object(self.po.home_screen.logout_button, wait_for=LOGIN_SCREEN)
            assert logout_log, "*** Assertion Error: Logout failed for {}".format(username)

        self.logging.info("*** Test Completed: {}".format(TITLE))
