from framework.assay_general.base_test_general import BaseTestGeneral
from framework.assay_general.constants import LOGIN_SCREEN
from framework.test.base_constants import ANIM_MIN_WAIT


class TestDevLogout(BaseTestGeneral):

    def test_dev_logout(self):
        self.log_start('Dev Logout Test')

        self.logging.info("+++ Try DEV LOGOUT when on login screen already")

        self.force_logout(wait_for_login_screen=False)
        self.sleep(ANIM_MIN_WAIT)  # Sleep to make sure any processing from the logout is done
        self.get_screen_stack(expect="scrnLogin1")

        self.wake_screen()
        self.touch_ui_object(self.po.login.password_field_log1stand, wait_for='NAME:SCRN_LOGIN2')
        self.force_logout(wait_for_login_screen=False)
        self.sleep(ANIM_MIN_WAIT)  # Sleep to make sure any processing from the logout is done
        self.get_screen_stack(expect="scrnLogin2")

        # Back to login1
        self.touch_ui_object(self.po.login.back_button, LOGIN_SCREEN)

        for i in range(3):
            self.do_login_admin()  # Log in as admin
            self.get_screen_stack(expect="scrnHome")  # Show the stack
            self.logging.info('+++ Logged in as admin, on home screen, now trying DEV LOGOUT')
            self.force_logout()  # Try DEV LOGOUT

        for i in range(3):
            self.do_login_admin()  # Log in as admin
            self.touch_ui_object(self.po.home_screen.settings_button, wait_for="SCRN_STG_MENU1")
            self.get_screen_stack(expect="scrnStgMenu1_Dynamic")
            self.logging.info('+++ Logged in as admin, on settings screen, now trying DEV LOGOUT')
            self.force_logout()

        self.do_login_admin()
        self.touch_ui_object(self.po.home_screen.settings_button, wait_for="SCRN_STG_MENU1")
        self.touch_ui_object(self.po.settings_po.test_management, wait_for="SCRN_STG_TESTMGMT")
        self.get_screen_stack(expect="scrnStgTstMgmtMenu")
        self.logging.info('+++ Logged in as admin, on test management settings screen, now trying DEV LOGOUT')
        self.force_logout()

        self.do_login_admin()
        self._open_the_door()
        self.touch_ui_object(self.po.home_screen.patient_test_button, wait_for="EVENT:{SOURCE:GUI,ID:8")
        self.logging.info('+++ Error 008 showing')
        self.touch_ui_object(self.po.errors.dynamic_button_3line_error)
        # No log message after confirm, so check current screen
        self.sleep(ANIM_MIN_WAIT)
        self.get_screen_stack(expect="closeDoor")
        self.logging.info('+++ Close door/cover animation showing, now DEV LOGOUT')
        self.force_logout()

        self.get_screen_stack(expect="scrnLogin1")

        self.log_complete()
