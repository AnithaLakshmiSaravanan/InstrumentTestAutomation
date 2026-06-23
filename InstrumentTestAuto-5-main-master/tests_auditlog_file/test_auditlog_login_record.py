from __future__ import absolute_import
import re

from framework.assay_general.constants import (ADMIN_PWD, GENERAL_USER_PWD, MANUFACTURER_PWD, ANIM_MIN_WAIT,
                                               LOGIN_SCREEN, SCREEN_LOGIN_2_INDICATOR)
from framework.config.ui_strings import UI_STRINGS
from framework.test.base_constants import TEST_START, TEST_COMPLETE, TEST_STEP, USERNAME_USER, ASSERTION_ERROR, \
    MANUFACTURER_LOGGED_IN
from framework.test.test import BaseTestCase
from tests_file_system.operator import Operator
from tests_file_system.operator_utils import check_default_operators, list_operators, delete_operators
from tests_file_system.operator_constants import (MANUFACTURING, USER, ADMIN)

# Regex pattern ensures the audit log line has a date and timestamp, 'INFO' label as well as the user details.
PREFIX_REGEX = r"\w{3} \w{3} [\d|\s]\d \d\d:\d\d:\d\d \d{4} \| INFO \| "
OPERATOR_LOGIN_REGEX = PREFIX_REGEX + r"Operator: (?P<id>.*)logged (?P<direction>in|out) as (?P<role>.*)"
CONNECT_FAILED_LOGIN_REGEX = PREFIX_REGEX + r"Operator: (?P<role>[\w\s]*), (?P<id>\w+) failed to Login"
CONNECT_EXPIRED_LOGIN_REGEX = PREFIX_REGEX + r"Operator: Failed to Login Operator (?P<id>\w+) as Expired"
CONNECT_DISABLED_LOGIN_REGEX = PREFIX_REGEX + r"Operator: Failed to Login Operator (?P<id>\w+) as Disabled"
CONNECT_BAD_USER_REGEX = PREFIX_REGEX + r"Operator: Failed to Login"
MANUFACTURER_FAILED_LOGIN_REGEX = PREFIX_REGEX + r"Operator: Manufacturer failed to log in"

LOGIN = 'in'
LOGOUT = 'out'
FAILED_LOGIN = 'failed'
EXPIRED_LOGIN = 'expired'
DISABLED_LOGIN = 'disabled'


class TestAuditLogLogin(BaseTestCase):
    """
     Verify the user log in entries in the audit log file.
     Log in, log out and failed login for built-in users and Fitlinxx added operators.
    """

    def setup(self):
        """
        Verify we're in built-in users mode, or return to built-in users mode.
        @return: None
        """
        super(TestAuditLogLogin, self).setup()
        try:
            check_default_operators()
        except AssertionError:
            opr_list = list_operators()
            delete_operators(self, opr_list)

    def teardown(self):
        """
        Ensure we're on the standalone LOGIN1 screen by touching the password field.  If we see LOGIN2 then we're on
        the right screen, if not restart the instrument to return to LOGIN1
        @return: None
        """
        serial_out = self.touch_ui_object(self.po.login.password_field_log1stand,
                                          wait_for=SCREEN_LOGIN_2_INDICATOR, timeout=30)
        if serial_out:
            self.touch_ui_object(self.po.shared_objects.back_button, wait_for=LOGIN_SCREEN, timeout=10)
        else:
            self.restart_uut()

    @staticmethod
    def _parse_audit_line(line):
        match_login_out = re.search(OPERATOR_LOGIN_REGEX, line)
        if match_login_out:
            return (
                str(match_login_out.group('id').strip()),  # The regex captures a trailing space for user id
                str(match_login_out.group('role')).lower(),
                str(match_login_out.group('direction'))
            )
        match_expired = re.search(CONNECT_EXPIRED_LOGIN_REGEX, line)
        if match_expired:
            return (
                str(match_expired.group('id').strip()),
                "",
                EXPIRED_LOGIN
            )
        match_disabled = re.search(CONNECT_DISABLED_LOGIN_REGEX, line)
        if match_disabled:
            return (
                str(match_disabled.group('id').strip()),
                "",
                DISABLED_LOGIN
            )

        match_failed = re.search(CONNECT_FAILED_LOGIN_REGEX, line)
        if match_failed:
            return (
                str(match_failed.group('id').strip()),  # The regex captures a trailing space for user id
                str(match_failed.group('role')).lower(),
                FAILED_LOGIN
            )
        match_manufacturer_failed = re.search(MANUFACTURER_FAILED_LOGIN_REGEX, line)
        if match_manufacturer_failed:
            return (
                "",  # Manufacturer user id is not output to audit log
                UI_STRINGS.MANUFACTURER_AUDIT_ROLE.lower(),
                FAILED_LOGIN
            )
        match_bad_username = re.search(CONNECT_BAD_USER_REGEX, line)
        if match_bad_username:
            return (
                "bad user",  # Manufacturer user id is not output to audit log
                "",
                FAILED_LOGIN
            )

    def _extract_login_event_details_from_audit(self):
        """
        Read the audit log then for each login related event, extract the user id, user role and 'direction'
        (event type - logIN, logOUT or FAILED login)
        Note roles for users (except manufacturer) are converted to lowercase to handle differing cases in audit log

        @return list of tuples of str: containing (user id, user role, in|out|failed)
        """
        audit_log_list = self.read_auditlog_file()
        self.logging.info("** ** Audit Log extract ** **\n{}\n** ** End Audit Log** **".format(audit_log_list))
        events_details = []
        for line in reversed(audit_log_list):  # Reversed so we find most recent entries first
            event = self._parse_audit_line(line)
            if event:
                events_details.append(event)
        self.logging.info("** ** LOGIN EVENT DETAILS: {}".format(events_details))
        return events_details

    def test_builtin_user_login(self):
        for username, password, role in [(ADMIN, ADMIN_PWD, UI_STRINGS.ADMIN_AUDIT_ROLE),
                           (USERNAME_USER, GENERAL_USER_PWD, UI_STRINGS.GENERAL_AUDIT_ROLE)]:
            self.logging.info(TEST_START + 'verify {} login details in auditlog'.format(role))

            role = role.lower()  # Check role in lowercase as case can differ
            self.do_login(password)
            self.sleep(ANIM_MIN_WAIT)
            self.touch_ui_object(self.po.home_screen.logout_button)
            self.sleep(ANIM_MIN_WAIT)

            user_roles_from_log = self._extract_login_event_details_from_audit()
            assert user_roles_from_log[0] == (username, role, LOGOUT), (
                "{} User Entry not Found in Audit Log.  Expected {} Actual {}".format(role, (username, role, LOGOUT),
                                                                                      (user_roles_from_log[0])))
            assert user_roles_from_log[1] == (username, role, LOGIN), (
                "{} User Entry not Found in Audit Log.  Expected {} Actual {}".format(role, (username, role, LOGIN),
                                                                                      (user_roles_from_log[1])))

            self.logging.info(TEST_COMPLETE + 'verify {} login details in auditlog'.format(role))

    def test_manufacturer_user(self):
        self.logging.info(TEST_START + 'verify Manufacturer login details in auditlog')
        self.do_login(MANUFACTURER_PWD)
        login_event_details = self._extract_login_event_details_from_audit()
        # manufacturer username not recorded in audit log, just role
        assert login_event_details[0] == (
            '', UI_STRINGS.MANUFACTURER_AUDIT_ROLE.lower(), LOGIN), "Manufacturer Entry not Found in Audit Log"
        self.logging.info(TEST_COMPLETE + 'verify Manufacturer login in auditlog')

    def test_failed_login(self):
        failed_msg = "INFO | Operator: Failed to Login"
        self.logging.info(TEST_START + 'verify failed login in auditlog')
        self.do_login("notapassword")
        self.auditlog_checklist([(failed_msg, "failed login not recorded in auditlog")])

        self.logging.info(TEST_COMPLETE + 'verify failed login in auditlog')

    def mfg_login_with_good_and_bad_pwd(self, operator):
        self.logging.info(TEST_STEP + 'Log in as {} Connect operator'.format(operator.username))
        self.do_connected_login(username=operator.username, password=operator.password,
                                expected_msg=MANUFACTURER_LOGGED_IN)
        self.sleep(ANIM_MIN_WAIT)
        self.touch_ui_object(self.po.errors.ok_button_102_error)

        self.logging.info(TEST_STEP + 'Expect a bad pwd err as {} Connect operator'.format(operator.username))
        self.do_connected_login(username=operator.username, password="x", expected_msg=UI_STRINGS.CONNECT_LOGIN_FAILED)

    def test_connected_logins(self):
        self.logging.info(TEST_START + 'Successful and failed logins; and logouts recorded in Connected Operators mode')
        user_role = UI_STRINGS.GENERAL_AUDIT_ROLE.lower()  # U in user isn't always capitalised
        admin_role = UI_STRINGS.ADMIN_AUDIT_ROLE.lower()
        mfg_role = UI_STRINGS.MANUFACTURER_AUDIT_ROLE.lower()

        self.logging.info(TEST_STEP + 'Add general & admin role Connect operators')
        general_operator = Operator(username='gerry', password='letmein', role=USER)
        general_operator.add_to_instrument(self)
        admin_operator = Operator(username='adam', password='abcd')
        admin_operator.add_to_instrument(self)
        manufacturer_operator = Operator(username=MANUFACTURING, password=MANUFACTURER_PWD)

        operators = [(general_operator, user_role), (admin_operator, admin_role)]

        for operator, _ in operators:
            self.logging.info(TEST_STEP + 'Log in as {} Connect operator'.format(operator.username))
            self.do_connected_login(username=operator.username, password=operator.password)
            self.sleep(ANIM_MIN_WAIT)

            self.touch_ui_object(self.po.home_screen.logout_button)
            self.sleep(ANIM_MIN_WAIT)

            self.logging.info(TEST_STEP + 'Expect a bad pwd err as {} Connect operator'.format(operator.username))
            self.do_connected_login(username=operator.username, password="x", expected_msg=UI_STRINGS.CONNECT_LOGIN_FAILED)

        self.logging.info(TEST_STEP + 'Bad username')
        self.do_connected_login(username="Z", password="z", expected_msg=UI_STRINGS.CONNECT_LOGIN_FAILED)
        # Wait to return to login 1 10s after failed login
        self.wait_for_serial_output(LOGIN_SCREEN, timeout=12)

        self.mfg_login_with_good_and_bad_pwd(manufacturer_operator)

        login_list = self._extract_login_event_details_from_audit()

        assert login_list[0] == ("", mfg_role, FAILED_LOGIN), \
            ASSERTION_ERROR + "Manufacturer failed login was not found in Audit Log. Found {}".format(login_list[0])
        assert login_list[1] == ("", mfg_role, LOGIN), \
            ASSERTION_ERROR + "Manufacturer login was not found in Audit Log. Found {}".format(login_list[1])
        assert login_list[2] == ("bad user", "", FAILED_LOGIN), \
            ASSERTION_ERROR + "Bad user failed login was not found in Audit Log. Found {}".format(login_list[2])

        login_types = [FAILED_LOGIN, LOGOUT, LOGIN]
        i = 3  # login list index to check
        for operator, role in reversed(
                operators):  # check operators in reverse order as audit log is ordered by most recent event
            for login_type in login_types:
                assert login_list[i] == (operator.username, role, login_type), \
                    (ASSERTION_ERROR +
                     "{} log {} message was not found in Audit Log. Index {} Found {}".format(role, login_type,
                                                                                              i, login_list[i]))
                i += 1

        self.logging.info("*** Teardown Step: Remove Connect operators")
        general_operator.delete_from_instrument(self)
        admin_operator.delete_from_instrument(self)
        self.sleep(ANIM_MIN_WAIT)

        self.logging.info(
            TEST_COMPLETE + 'Successful and failed logins; and logouts recorded in Connected Operators mode')

    def test_connected_expired(self):
        self.logging.info(TEST_START + 'Expired operator in Connected Operators mode')

        self.logging.info(TEST_STEP + 'Add expired Connect operator')
        expired_operator = Operator(username='X', password='x', role=USER, exp_year=2020, exp_day=1, exp_month=1)
        expired_operator.add_to_instrument(self)

        # Give time for new screen
        self.sleep(5)

        self.do_connected_login(username=expired_operator.username, password=expired_operator.password,
                                expected_msg="User Account Expired")

        login_list = self._extract_login_event_details_from_audit()

        assert login_list[0] == (expired_operator.username, "", EXPIRED_LOGIN), \
            ASSERTION_ERROR + "Expired user failed login was not found in Audit Log. Found {}".format(login_list[0])
