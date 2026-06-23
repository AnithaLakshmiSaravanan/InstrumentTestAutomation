from __future__ import absolute_import
from framework.assay_general.constants import HOME_SCREEN_INDICATOR, LOGIN_SCREEN
from framework.password.base_test_password import BaseTestPassword
from tests_file_system.operator import Operator


class TestAutoLoginThenConnect(BaseTestPassword):

    @classmethod
    def teardown_class(cls, **kwargs):
        cls.logging.info("TestAutoLoginThenConnect teardown_class: Doing factory reset to reset the auto-login setting")
        TestAutoLoginThenConnect().factory_reset()
        super(TestAutoLoginThenConnect, cls).teardown_class(format_sd=False)

    def test_autologin_then_connect(self):
        LOGOUT_MINUTES = 2
        TITLE = "Check that we get connected login screen after autologin autologout"
        self.logging.info("*** Test Start: {}".format(TITLE))

        # Settings get applied on login screen only, so do those first
        self.set_autologout_time(LOGOUT_MINUTES)

        # Now settings are applied, Langauge menu is removed from settings screen
        self.toggle_autologin(language_menu=False)

        self.logging.info("Log out of admin and autologin as general user")
        self.touch_ui_object(self.po.settings_po.home_button)
        self.wait_for_serial_output(HOME_SCREEN_INDICATOR, test_step=True)
        self.touch_ui_object(self.po.home_screen.logout_button)
        self.wait_for_serial_output(HOME_SCREEN_INDICATOR, test_step=True)

        self.logging.info("Add a connected user")
        connected_username = "jim"
        connected_pwd = "bob"
        Operator(connected_username, connected_pwd, "Dr", "Jimbob", "K", "McManus").add_to_instrument(self)

        self.logging.info("Wait for autologout")
        self.wait_for_serial_output(LOGIN_SCREEN, test_step=True, timeout=(LOGOUT_MINUTES * 60) + 10)
        self.logging.info("Expect timeout on home screen as autologin now disabled")
        log = self.wait_for_serial_output(HOME_SCREEN_INDICATOR, timeout=30)
        assert not log, "Expected NOT to get home screen as connect operator overrode the autologin"

        self.logging.info("Check we can log in as new user")
        log = self.do_connected_login(connected_username, connected_pwd)
        assert "Operator: {} logged in as Administrator".format(connected_username) in log, \
            "Expected connected admin user operator log in"

        self.logging.info("*** Test Completed: {}".format(TITLE))
