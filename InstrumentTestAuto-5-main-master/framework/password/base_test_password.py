"""
    Basic class to incorporate methods needed to automate password change, reset, etc
"""
from __future__ import absolute_import
import datetime
import re

from framework.assay_general.base_test_general import BaseTestGeneral
from framework.assay_general.constants import SETTINGS_SCREEN, ADMIN_PWD, HOME_SCREEN_INDICATOR
from framework.config.ui_strings import UI_STRINGS
from framework.test.base_constants import OK_STATUS, ANIM_MIN_WAIT,  \
    CHANGE_PWD_NEW_PWD_SCREEN, USERNAME_USER, USERNAME_ADMIN, ACCESS_CONTROL_SCREEN, ACCESS_CONTROL_CONFIRM_PASSWORD, \
    ACCESS_CONTROL_WRONG_MENU_ITEM


class BaseTestPassword(BaseTestGeneral):
    """
        Class to handle testing around password changes, resets, etc

        Terminology:
            PRAC:   Password Reset Authentication Code
                    (code that can be entered in to login screen to reset password)
            PRRC:   Password Reset Request Code
                    (code shown on screen that is given to support who will give back a PRAC)
    """
    MAX_RESET_CODES = 10

    def read_reset_code_table(self):
        """
            Get list of reset code entries: list of dictionaries with these fields:
                valid: boolean
                created: datetime of creation (expiry will be 1 week later)
                hash: str (partial) hash of the PRAC
            N.B. the PRACs themselves are not returned
        @return: list of dictionaries
        """
        REGEXP_CODE_TABLE = r"\d: (.*), ([i ][n ]valid), (\S+-\S+-\S+ \S+:\S+:\S+)"
        DATE_FORMAT = "%Y-%m-%d %H:%M:%S"
        log = self.wait_for_serial_output("}}",
                                          wrapped_command="DEV PASSWORD_RESET_LIST",
                                          error_condition="ERROR_FILE_OPEN_FAIL")

        if log:
            table = re.findall(REGEXP_CODE_TABLE, log)
            return [{"valid": code[1] != "invalid",
                     "created": datetime.datetime.strptime(str(code[2]), DATE_FORMAT),
                     "hash": str(code[0])
                     } for code in table
                    ]
        else:
            return []

    def add_prac(self, code, valid=True, expiry=None):
        """
        Use API to add a specific reset PRAC, validity and creation time.
        PRAC must be 6 char uppercase alphanum only, with no letter I or O
        @param code: str: New code to set.
        @param valid: boolean: (optional) Code is set as valid or invalid
        @param expiry: int : (optional) expire N seconds from now
        @return:
        """
        CREATED_FORMAT = "%y%m%d%H%M%S"
        CODE_LIFETIME = datetime.timedelta(days=7)
        assert code == code.upper(), "Code must be in uppercase"
        assert len(code) == 6, "Code must be 6 characters"
        assert "O" not in code, "No letter Os in code"
        assert "I" not in code, "No letter Is in code"
        assert "-" not in code, "No hyphens in code"
        if expiry:
            created = datetime.datetime.now() - CODE_LIFETIME + datetime.timedelta(seconds=expiry)
        else:
            created = datetime.datetime.now()
        cmd = "DEV PASSWORD_RESET_AUTH {} {} {}".format(code, int(valid),
                                                        datetime.datetime.strftime(created, CREATED_FORMAT))
        log = self.wait_for_serial_output(OK_STATUS, wrapped_command=cmd, test_step=True)
        return log

    def enter_new_password_and_confirm(self, new_password, expect_return='SCRN_LOGIN1', expect_error=None,
                                       confirm_password=None, proceed=True):
        """
        On change password screen: enter the new password; enter confirm new password;
            select Done; optionally select Proceed.
        @param new_password: str : New password to set
        @param expect_return: str: expected screen message to return to after entry, default is login screen
        @param expect_error: Optional str: if specified, expect given error on entering new password
        @param confirm_password: Optional str: if specified, enter a different password in confirmation box
        @param proceed: Optional bool: True to press Proceed button on confirm change of password modal (ALERT 039).
        @return: str: log
        """
        self.touch_ui_object(self.po.settings_po.change_password_new_password_field_nokbd)
        self.sleep(ANIM_MIN_WAIT)
        self.text_entry(new_password, start_upper=False)
        # Rather than tap the confirm field, press down button to move there, as this is more consistent across layouts
        self.touch_ui_object(self.po.keyboard.kb_down_arrow_button)
        self.sleep(ANIM_MIN_WAIT)
        if confirm_password:
            self.text_entry(confirm_password, start_upper=False)
        else:
            self.text_entry(new_password, start_upper=False)
        self.logging.info('New password entered in both fields')
        self.sleep(ANIM_MIN_WAIT)
        self.touch_ui_object(self.po.settings_po.done_button)
        if expect_error:
            log = self.wait_for_serial_output(expect_error, timeout=10)
            return log
        else:
            self.wait_for_serial_output(UI_STRINGS.CONFIRM_NEW_PASSWORD, timeout=10, test_step=True)
        if proceed:
            self.touch_ui_object(self.po.settings_po.change_password_proceed_button)
            log = self.wait_for_serial_output(expect_return, timeout=10)
            return log

    def cancel_and_discard(self):
        """
            If we are on STGCHANGEPASS3 screen and wish to cancel and discard
        @return: None
        """
        self.sleep(ANIM_MIN_WAIT)
        self.touch_ui_object(self.po.settings_po.cancel_button, wait_for=UI_STRINGS.DISCARD_CHANGES)
        self.touch_ui_object(self.po.settings_po.discard_changes_confirm_button)

    def generate_reset_code(self):
        """ Generate code onscreen and grab PRAC from log e.g.
            PRAC: A1B2C3
            PRRCs have hyphens, so exclude them
        @return: str: Password Reset Authorisation Code (PRAC)
        """
        REGEXP_PRAC = r"PRAC: ([0-9A-Z]{3,})"

        # Assume on login1
        # As with pwd wake up screen first just in case
        self.touch_ui_object(self.po.shared_objects.status_bar)

        # Press forgot password
        self.touch_ui_object(self.po.login.forgotten_pwd_button_log1stand,
                             wait_for="EVENT:{SOURCE:GUI,ID:0,NAME:Forgot",
                             test_step=True)
        self.sleep(ANIM_MIN_WAIT)
        # Press reset
        self.touch_ui_object(self.po.login.reset_button_fpwd)
        log = self.wait_for_serial_output(UI_STRINGS.RESET_ADMIN_PASSWORD,
                                          test_step=True)
        self.touch_ui_object(self.po.login.ok_button_resetcode)
        self.sleep(ANIM_MIN_WAIT)
        prac = re.search(REGEXP_PRAC, log, flags=re.MULTILINE)
        if prac:
            return str(prac.group(1))
        else:
            # Debug if we didn't get a code
            self.logging.info("DBG (no PRAC found on generation)\n{}\nDBG".format(log))
            assert False, "No PRAC found in log when generating PRRC"

    def restore_default_passwords(self):
        """
        Use API to restore default passwords, useful for teardown
        @return: str: log
        """
        return self.wait_for_serial_output(OK_STATUS, wrapped_command="DEV PASSWORD_RESET")

    def enter_confirmatory_admin_password(self, admin_password=ADMIN_PWD):
        """
        When entering Change password or Access Control, enter the given admin password
        @param admin_password: str: current admin credentials
        @return: None
        """
        self.logging.info('Enter admin pwd again to confirm authorisation')
        self.touch_ui_object(self.po.settings_po.change_password_admin_password_field)
        self.sleep(ANIM_MIN_WAIT)
        self.text_entry(admin_password)
        self.touch_ui_object(self.po.settings_po.next_button)

    def navigate_to_change_password(self, user, login_before=True, admin_password=ADMIN_PWD, language_option=True):
        """
        From login screen (or home screen if login_before=False), get to the STGCHANGEPASS3 screen by navigating menus
        and entering admin password
        @param user: str: USERNAME_USER or USERNAME_ADMIN, depending on which user's password we are changing
        @param login_before: Optional bool: If True, logs in with default built-in admin password first
        @param admin_password: Optional str: the admin user password to use (defaults to default built-in admin)
        @param language_option: Optional bool: True if the Language menu option is visible.  The Language menu option
        is hidden from Settings screen if a connect auto-logout time has been set via the SETTINGS console command
        @return: None
        """
        if login_before:
            self.do_login_admin()

        if user == USERNAME_ADMIN:
            chosen_button_for_selected_user = self.po.settings_po.change_password_admin_button
        elif user in [USERNAME_USER, "general", "general_user"]:
            chosen_button_for_selected_user = self.po.settings_po.change_password_general_user_button
        else:
            assert False, "Unknown built-in user change password request ('admin' or 'user' accepted): {}".format(user)

        self.logging.info('Go to settings > change pwd > change {} pwd'.format(user))
        self.touch_ui_object(self.po.home_screen.settings_button)
        self.wait_for_serial_output(SETTINGS_SCREEN)
        if language_option:
            self.touch_ui_object(self.po.settings_po.change_password)
            # There's no console message for entering the admin/general password choice screen unfortunately
            # but if we get the access control screen by mistake, then there is one
            self.logging.info("We expect this next wait to timeout if all is well")
            wrong_button = self.wait_for_serial_output(ACCESS_CONTROL_CONFIRM_PASSWORD, timeout=5)
            if wrong_button:
                self.logging.info("Wrong button pressed, try again")
                # Go back to settings
                self.touch_ui_object(self.po.shared_objects.back_button, wait_for=SETTINGS_SCREEN)
                # Try the other location
                self.touch_ui_object(self.po.settings_po.change_password_no_language)
        else:
            self.touch_ui_object(self.po.settings_po.change_password_no_language)
        self.sleep(ANIM_MIN_WAIT)
        self.logging.info("Choose user to change password for")
        self.touch_ui_object(chosen_button_for_selected_user)
        self.wait_for_serial_output(ACCESS_CONTROL_CONFIRM_PASSWORD, test_step=True)
        self.sleep(ANIM_MIN_WAIT)
        self.enter_confirmatory_admin_password(admin_password)

    def change_builtin_password(self, user, new_password, login_before=True, logout_after=True,
                                admin_password=ADMIN_PWD):
        """
        Change a built-in user password
        @param user: str: USERNAME_USER or USERNAME_ADMIN, depending on which user we are changing
        @param new_password: str|unicode : new password to set
        @param login_before: boolean: If true, logs in with admin password first (default True)
        @param logout_after: boolean: If true, logs out after changing (default True)
        @param admin_password: str: the admin user password to use, defaults to factory default
        @return: None
        """
        self.navigate_to_change_password(user, login_before, admin_password)
        self.wait_for_serial_output(CHANGE_PWD_NEW_PWD_SCREEN,
                                    timeout=10,
                                    test_step=True)

        self.logging.info("Now set new pwd")
        self.enter_new_password_and_confirm(new_password, expect_return=SETTINGS_SCREEN)
        if logout_after:
            self.logging.info("Log out")
            self.touch_ui_object(self.po.settings_po.home_button)
            self.sleep(ANIM_MIN_WAIT)
            self.touch_ui_object(self.po.home_screen.logout_button)
            self.sleep(ANIM_MIN_WAIT)

    def change_builtin_pwds(self, new_admin_pwd, new_user_pwd):
        """
        Set both user and admin passwords without logging out in between, uses
        new_admin password to confirm when changing general user password
        If successful, ends on home screen as admin user

        @param new_admin_pwd: str|unicode : new admin password to set
        @param new_user_pwd: str|unicode : new user password to set
        @return: None
        """
        self.logging.info("Changing user and admin passwords")
        self.change_builtin_password(USERNAME_ADMIN, new_admin_pwd,
                                     logout_after=False)
        self.touch_ui_object(self.po.settings_po.home_button)
        assert self.wait_for_serial_output(HOME_SCREEN_INDICATOR, timeout=10)
        self.change_builtin_password(USERNAME_USER, new_user_pwd,
                                     admin_password=new_admin_pwd,
                                     login_before=False,
                                     logout_after=False)
        self.touch_ui_object(self.po.settings_po.home_button)
        assert self.wait_for_serial_output(HOME_SCREEN_INDICATOR, timeout=10)
        self.logging.info("Changed user and admin passwords")

    def pwd_change_with_error(self, user, pwd,
                              expect_error, assert_msg, ok_button,
                              confirm_password=None,
                              admin_password=ADMIN_PWD):
        """
        Attempt to change password, but for error scenarios. Expect the error given.
        Assumes default admin pwd by default
        Returns to home screen afterward
        @param user: str: USERNAME_USER or USERNAME_ADMIN, depending on which user we are changing
        @param pwd: str: new password to set
        @param expect_error: str: expected console error to see
        @param assert_msg: str: assert failure message to give if error not seen
        @param ok_button: tuple: GUI object to dismiss error dialog after error occurs
        @param confirm_password: Optional str: If specified, a different string to use in password confirmation
        @param admin_password: Optional str: If specified, override the admin password used
        @return: None
        """
        self.navigate_to_change_password(user, login_before=False, admin_password=admin_password)
        self.wait_for_serial_output(CHANGE_PWD_NEW_PWD_SCREEN,
                                    timeout=10,
                                    test_step=True)
        log = self.enter_new_password_and_confirm(pwd, expect_error=expect_error, confirm_password=confirm_password)
        assert log, assert_msg
        # press ok on dialog
        self.touch_ui_object(ok_button)
        # Exit out of change password and settings
        self.touch_ui_object(self.po.settings_po.cancel_button)
        self.touch_ui_object(self.po.settings_po.discard_changes_confirm_button)
        self.touch_ui_object(self.po.settings_po.home_button)

    def navigate_to_access_control(self, do_admin_login=True, admin_password=ADMIN_PWD, language_option=True):
        """
        Get to the Access Control menu, including admin login if arg set
        @param admin_password: Optional str: if set, use a different admin password to default,
                               if None then stop at confirm pwd screen
        @param do_admin_login: boolean: Do admin login at start (default True)
        @param language_option: boolean: Setting menu will have Language option (default True). Language option
                                         disappears when instrument is connected.
        @return: None
        """
        if do_admin_login:
            self.do_login(admin_password)
        self.touch_ui_object(self.po.home_screen.settings_button)
        self.wait_for_serial_output(SETTINGS_SCREEN, test_step=True)
        if language_option:
            access_control = self.po.settings_po.access_control
        else:
            access_control = self.po.settings_po.access_control_no_language
        self.touch_ui_object(access_control)
        success = self.wait_for_serial_output(ACCESS_CONTROL_CONFIRM_PASSWORD,
                                              error_condition=ACCESS_CONTROL_WRONG_MENU_ITEM)
        if not success and language_option:
            # We might have hit About by mistake
            # Back to settings menu
            self.touch_ui_object(self.po.shared_objects.back_button)
            self.wait_for_serial_output(SETTINGS_SCREEN, test_step=True)
            # Try other location for access control
            self.touch_ui_object(self.po.settings_po.access_control_no_language)
            success = self.wait_for_serial_output(ACCESS_CONTROL_CONFIRM_PASSWORD)
        assert success, "Could not get to access control admin password confirmation screen"

        if admin_password:
            self.sleep(ANIM_MIN_WAIT)
            self.enter_confirmatory_admin_password(admin_password)
            self.wait_for_serial_output(ACCESS_CONTROL_SCREEN, test_step=True)

    def toggle_access_control_toggle(self, toggle):
        """
        Toggle the toggle, then done and confirm and check we return to settings screen
        @param toggle: GUI object to toggle
        @return: log str
        """
        self.touch_ui_object(toggle)
        self.touch_ui_object(self.po.settings_po.done_button)
        self.touch_ui_object(self.po.settings_po.access_control_builtin_confirm_button)
        return self.wait_for_serial_output(SETTINGS_SCREEN, test_step=True)

    def toggle_critical_access(self, do_admin_login=True, admin_password=ADMIN_PWD):
        """
        From login screen, log in as admin and enable (or disable, if enabled) Critical Access
        Leaves us on settings screen if it succeeds
        Assumes all other settings are default
        @param admin_password: Optional str: if set, use a different admin password
        @param do_admin_login: boolean
        @return: log str
        """
        self.navigate_to_access_control(do_admin_login=do_admin_login, admin_password=admin_password)
        return self.toggle_access_control_toggle(self.po.settings_po.access_control_builtin_critical_access_toggle)

    def toggle_autologin(self, do_admin_login=True, admin_password=ADMIN_PWD, language_menu=True):
        """
        From login screen, log in as admin and enable (or disable, if enabled) autologin
        Leaves us on settings screen if it succeeds
        Assumes all other settings are default
        @param admin_password: Optional str: if set, use a different admin password
        @param do_admin_login: boolean (default True)
        @param language_menu: boolean: Setting menu will have Language option (default True)
        @return: log str
        """
        self.navigate_to_access_control(do_admin_login=do_admin_login,
                                        admin_password=admin_password,
                                        language_option=language_menu)
        return self.toggle_access_control_toggle(self.po.settings_po.access_control_builtin_auto_login_toggle)

    def do_login_critical_access(self):
        """
        Log in as critical access
        As per other do_login, assume we are on login page
        Also assumes critical access is enabled
        @return: None
        """
        # TODO: when POC-19066 fixed, change CRITICAL_LOGIN to a proper message
        CRITICAL_LOGIN = HOME_SCREEN_INDICATOR

        self.touch_ui_object(self.po.login.forgotten_pwd_button_log1stand)
        self.touch_ui_object(self.po.login.critical_button_crit_fpwd)
        return self.wait_for_serial_output(CRITICAL_LOGIN, test_step=False)

    def toggle_quick_access(self, admin_password, gen_user_only=True):
        """
        From Home screen, toggle quick access setting & return to Home screen.  This version of the Access Control
        screen will only be present when Connect users are present.
        @param admin_password: str: Password to enter on confirm admin password screen that is displayed
            before Access Control.
        @param gen_user_only: True to toggle the general users quick access setting, False to additionally toggle the
            Admin users quick access setting.
        @return: None
        """
        self.touch_ui_object(self.po.home_screen.settings_button, wait_for=SETTINGS_SCREEN)
        self.touch_ui_object(self.po.settings_po.connect_access_control_admin, wait_for=ACCESS_CONTROL_CONFIRM_PASSWORD)

        self.enter_confirmatory_admin_password(admin_password=admin_password)
        self.wait_for_serial_output(ACCESS_CONTROL_SCREEN, test_step=True)

        if not gen_user_only:
            self.touch_ui_object(self.po.settings_po.access_control_connect_admin_quick_access_toggle)
        # If turning off both general user and admin user quick access, we need to tap both toggles.
        # If turning on, this tap will have no effect as general access is toggled and disabled if admin access toggled.
        self.touch_ui_object(self.po.settings_po.access_control_connect_user_quick_access_toggle)

        self.touch_ui_object(self.po.settings_po.done_button)
        self.touch_ui_object(self.po.settings_po.access_control_builtin_confirm_button, wait_for=SETTINGS_SCREEN)
        self.touch_ui_object(self.po.settings_po.home_button, wait_for=HOME_SCREEN_INDICATOR)
