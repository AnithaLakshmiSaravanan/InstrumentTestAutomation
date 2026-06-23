from framework.assay_general.constants import LOGIN_SCREEN
from framework.password.base_test_password import BaseTestPassword


class TestAutodetectDialog(BaseTestPassword):

    def test_modal_button_detect(self):
        self.log_start("Start checking auto modal button detect")

        # Enable critical access so we can get the vertical version of the forgot password modal
        # This also wakes up the screen and logs in
        self.toggle_critical_access()
        # Go back to LOGIN_SCREEN
        self.touch_ui_object(self.po.settings_po.home_button)
        self.touch_ui_object(self.po.home_screen.logout_button, wait_for=LOGIN_SCREEN)

        # Easiest modal to bring up is forgot password one (on login screen)
        self.po.login.forgotten_pwd_button_log1stand.touch(wait_for="EVENT:{SOURCE:GUI,ID:0,NAME:Forgot password",
                                                           test_step=True
                                                           )
        self.sleep(3)  # Wait for modal to fully appear
        # If we want to see what we're detecting, uncomment the line below to grab a screenshot:
        #self.screenshot_to_log(0, 850, max_slice_height=10, ax=0, bx=479)
        modal_buttons = self.autodetect_modal_buttons()
        self.logging.info(f"Found {len(modal_buttons)} modal buttons")

        if modal_buttons:
            modal_buttons[1].touch(wait_for="PRAC", test_step=True)

        self.log_complete()
