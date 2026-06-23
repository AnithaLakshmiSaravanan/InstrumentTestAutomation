from __future__ import absolute_import
from framework.assay_general.constants import HOME_SCREEN_INDICATOR, SETTINGS_SCREEN, \
    LOGIN_SCREEN
from framework.config.ui_strings import UI_STRINGS
from framework.password.base_test_password import BaseTestPassword
from framework.test.base_constants import (ACCESS_CONTROL_CONFIRM_PASSWORD,
                                           AUDIT_ACCESS_SETTINGS_CHANGE,
                                           AUDIT_QUICK_ACCESS_GENERAL_DISABLED, AUDIT_QUICK_ACCESS_GENERAL_ENABLED,
                                           AUDIT_QUICK_ACCESS_ADMIN_DISABLED, AUDIT_QUICK_ACCESS_ADMIN_ENABLED,
                                           AUDIT_USER_QUICK_LOGIN, AUDIT_ADMIN_QUICK_LOGIN, MANUFACTURER_PWD,
                                           MANUFACTURER_LOGGED_IN, AUDIT_FAIL_LOGIN_CONNECT_ADMIN,
                                           AUDIT_LOGOUT_CONNECT_GENERAL, AUDIT_PWD_CONFIRM_CONNECT,
                                           AUDIT_FACRST_INVALID_PW_CONNECT, AUDIT_MANUFACTURER_LOGIN,
                                           AUDIT_FAIL_LOGIN, ANIM_MIN_WAIT)
from framework.test.base_constants import TEST_STEP, TEST_START, TEST_COMPLETE, ASSERTION_ERROR
from tests_file_system.operator import Operator
from tests_file_system.operator_constants import ADMIN, USER, MANUFACTURING


class TestQuickAccessAudit(BaseTestPassword):

    @classmethod
    def teardown_class(cls, **kwargs):
        cls.logging.info("TestQuickAccessAudit teardown_class: Doing factory reset to reset the quick access setting")
        TestQuickAccessAudit().factory_reset()
        super(TestQuickAccessAudit, cls).teardown_class(format_sd=False)

    def setup(self):
        # define connect operators
        self.admin_op = Operator(username="opradmin", password="adminpw", role=ADMIN)
        self.user_op = Operator(username="oprgenuser", password="letmein", role=USER)
        # Add Connect operators to the instrument
        self.admin_op.add_to_instrument(self)
        self.user_op.add_to_instrument(self)
        # Set a Connect setting to put instrument in connected mode.
        self.set_autologout_time(10)

    def test_quick_access_audit(self):
        """ Jama test case: V5P2-SSYSVRF-16411
        Workout of Quick Access feature (Connect operator mode)
        """
        TITLE = "Audit logging for quick access actions"
        WRONG_PASSWORD = "fa"
        WRONG_USERNAME = "op"
        self.logging.info(TEST_START + TITLE)

        self.logging.info(TEST_STEP + "Log in as admin; Turn on quick access for general level users; Log out again")
        self.do_connected_login(self.admin_op.username, self.admin_op.password)
        self.toggle_quick_access(self.admin_op.password)
        self.touch_ui_object(self.po.home_screen.logout_button, wait_for=LOGIN_SCREEN)

        self.logging.info(TEST_STEP + "Attempt log in as Connect admin with wrong password to get failed login event.")
        self.do_connected_login(self.admin_op.username, WRONG_PASSWORD,
                                quick_access=True, expected_msg=UI_STRINGS.CONNECT_LOGIN_FAILED)
        self.sleep(11)  # Wait 10s for failed login modal to disappear

        self.logging.info(TEST_STEP + "Log in as general level Connect user with no password")
        self.do_connected_login(self.user_op.username, quick_access=True)

        self.logging.info(TEST_STEP + "Switch to Connect admin user then disable quick access")
        self.touch_ui_object(self.po.home_screen.logout_button, wait_for=LOGIN_SCREEN)
        self.do_connected_login(self.admin_op.username, self.admin_op.password, quick_access=True)
        self.toggle_quick_access(self.admin_op.password)

        self.logging.info(TEST_STEP + "Enable quick access for all Connect users; Log out again.")
        self.toggle_quick_access(self.admin_op.password, gen_user_only=False)
        self.touch_ui_object(self.po.home_screen.logout_button, wait_for=LOGIN_SCREEN)

        self.logging.info(TEST_STEP + "Failed login by entering username that doesn't exist")
        self.do_connected_login(WRONG_USERNAME, expected_msg=UI_STRINGS.CONNECT_LOGIN_FAILED, quick_access=True)
        self.sleep(11)  # Wait 10s for failed login modal to disappear

        self.logging.info(TEST_STEP + "Quick access login as Connect admin user")
        self.do_connected_login(self.admin_op.username, quick_access=True)

        self.logging.info(TEST_STEP + "Admin password still required to access Access Control screen")
        self.touch_ui_object(self.po.home_screen.settings_button, wait_for=SETTINGS_SCREEN)
        self.touch_ui_object(self.po.settings_po.connect_access_control_admin, wait_for=ACCESS_CONTROL_CONFIRM_PASSWORD)
        self.touch_ui_object(self.po.settings_po.back_button, wait_for=SETTINGS_SCREEN)

        self.logging.info(TEST_STEP + "Enter the wrong password in Factory Reset modal, doesn't do factory reset")
        self.touch_ui_object(self.po.settings_po.connect_factory_reset_admin)
        self.touch_ui_object(self.po.alerts.alert013_factory_reset.confirm_factory_reset_yes_button)
        self.text_entry(WRONG_PASSWORD)
        self.touch_ui_object(self.po.alerts.alert014_enter_password.authenticate_factory_reset_reset_button,
                             wait_for=UI_STRINGS.INVALID_CREDENTIALS, test_step=True)
        self.touch_ui_object(self.po.settings_po.ok_button_invalid_password, wait_for=SETTINGS_SCREEN)
        self.touch_ui_object(self.po.settings_po.back_button, wait_for=HOME_SCREEN_INDICATOR)

        self.logging.info(TEST_STEP + "Log out, then in as manufacturer user - should work in quick access mode")
        self.touch_ui_object(self.po.home_screen.logout_button, wait_for=LOGIN_SCREEN)
        self.do_connected_login(MANUFACTURING, MANUFACTURER_PWD, quick_access=True, expected_msg=MANUFACTURER_LOGGED_IN)

        # Handle no USB stick error
        self.sleep(ANIM_MIN_WAIT)
        self.touch_ui_object(self.po.errors.ok_button_102_error)

        self.logging.info(TEST_STEP + "Disable quick access for all users")
        self.do_connected_login(self.admin_op.username, quick_access=True)
        self.toggle_quick_access(self.admin_op.password, gen_user_only=False)

        self.logging.info(TEST_STEP + "Check audit log records the relevant events")
        AUDITLOG_CHECKS = (
            (AUDIT_ACCESS_SETTINGS_CHANGE.format(self.admin_op.username),
             ASSERTION_ERROR + "Did not find access setting change by {} in audit log".format(self.admin_op.username)
             ),
            (AUDIT_QUICK_ACCESS_GENERAL_ENABLED,
             ASSERTION_ERROR + "Did not find general user quick access enablement in audit log"
             ),
            (AUDIT_FAIL_LOGIN_CONNECT_ADMIN.format(self.admin_op.username),
             ASSERTION_ERROR + "Did not find failed {} admin login in audit log".format(self.admin_op.username)
             ),
            (AUDIT_USER_QUICK_LOGIN.format(self.user_op.username),
             ASSERTION_ERROR + "Did not find {} general Connect user login in audit log".format(self.user_op.username)
             ),
            (AUDIT_LOGOUT_CONNECT_GENERAL.format(self.user_op.username),
                "Did not find {} general Connect user logout in audit log".format(self.user_op.username)
             ),
            (AUDIT_PWD_CONFIRM_CONNECT.format(self.admin_op.username),
             "Did not find {} password confirmation for STGCHANGEPASS2 in audit log".format(self.admin_op.username)
             ),
            (AUDIT_QUICK_ACCESS_GENERAL_DISABLED,
             ASSERTION_ERROR + "Did not find general user quick access disablement in audit log"
             ),
            (AUDIT_QUICK_ACCESS_ADMIN_ENABLED,
             ASSERTION_ERROR + "Did not find admin user quick access enablement in audit log"
             ),
            (AUDIT_FAIL_LOGIN,
             "Did not find failed login (unknown user) message in audit log"
             ),
            (AUDIT_ADMIN_QUICK_LOGIN.format(self.admin_op.username),
             ASSERTION_ERROR + "Did not find {} admin quick login in audit log".format(self.admin_op.username)
             ),
            (AUDIT_FACRST_INVALID_PW_CONNECT.format(self.admin_op.username),
             ASSERTION_ERROR + "Did not  find invalid {} password for factory reset in audit log".format(
                 self.admin_op.username)
             ),
            (AUDIT_QUICK_ACCESS_ADMIN_DISABLED,
             ASSERTION_ERROR + "Did not find quick access disablement for admins in audit log"
             ),
            (AUDIT_MANUFACTURER_LOGIN,
             ASSERTION_ERROR + "Did not find Manufacturer login in audit log"
             )
        )
        self.auditlog_checklist(AUDITLOG_CHECKS)

        self.logging.info(TEST_COMPLETE + TITLE)
