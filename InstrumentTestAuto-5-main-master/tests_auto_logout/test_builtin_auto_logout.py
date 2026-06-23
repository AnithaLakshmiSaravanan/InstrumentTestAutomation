from datetime import timedelta

from framework.assay_general.constants import LOGIN_SCREEN, ADMIN_PWD, GENERAL_USER_PWD, HOME_SCREEN_INDICATOR
from framework.test.base_constants import USERNAME_ADMIN, USERNAME_USER, TEST_STEP, ASSERTION_ERROR
from framework.test.test import BaseTestCase
from framework.util.datacheck import are_times_within_seconds


class TestBuiltinAutoLogout(BaseTestCase):

    def test_builtin_auto_logout(self):
        EXPECTED_AUTO_LOGOUT = timedelta(minutes=55)
        AUTO_LOGOUT_TOLERANCE = 10
        auto_logout_timeout = EXPECTED_AUTO_LOGOUT.seconds + AUTO_LOGOUT_TOLERANCE

        USERS = {USERNAME_ADMIN: ADMIN_PWD,
                 USERNAME_USER: GENERAL_USER_PWD}
        self.log_start("V5P2-SSYSVRF-6157 Test builtin users are automatically logged out after 55 mins by default")

        for username, pwd in USERS.items():
            login_log = self.do_login(pwd, clear_timestamps=False)

            self.logging.info(TEST_STEP + "Wait 55m for {} to auto logout".format(username))
            auto_logout_log = self.wait_for_serial_output(LOGIN_SCREEN, test_step=True, timeout=auto_logout_timeout,
                                                          clear_timestamps=False)

            self.logging.info(TEST_STEP + "Calculate how long the automatic logout took")
            login_time = self.get_time_of_log_line(login_log, HOME_SCREEN_INDICATOR)
            logout_time = self.get_time_of_log_line(auto_logout_log, LOGIN_SCREEN)
            actual_auto_logout = logout_time - login_time

            self.logging.info(TEST_STEP + "Verify automatic logout was 55 mins (give or take 10s)")
            assert are_times_within_seconds(EXPECTED_AUTO_LOGOUT, actual_auto_logout, AUTO_LOGOUT_TOLERANCE), \
                ASSERTION_ERROR + "Expected {} to auto logout in {}, but it took {}".format(username,
                                                                                            EXPECTED_AUTO_LOGOUT,
                                                                                            actual_auto_logout)

        self.log_complete()
