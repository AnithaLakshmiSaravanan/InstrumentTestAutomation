from framework.assay_general.base_test_general import BaseTestGeneral
from framework.assay_general.constants import SETTINGS_SCREEN
from framework.test.base_constants import WARN_SYSTEM_POWERING_OFF, ANIM_MIN_WAIT, OK_STATUS

"""
Power off messages example log:
[2025-11-28T16:21:47.171]EVENT:{SOURCE:SCH,ID:268435456,NAME:SCH_EVENT_EXIT, PAYLOAD:{SCH_STATE_IDLE}}
[2025-11-28T16:21:47.171]EVENT:{SOURCE:SCH,ID:536870912,NAME:SCH_EVENT_ENTRY, PAYLOAD:{SCH_STATE_IN_SHUTDOWN}}
[2025-11-28T16:21:47.277]EVENT:{SOURCE:SYS,ID:0,NAME:SYSTEM POWER OFF, PAYLOAD:{NULL}}
[2025-11-28T16:21:47.281]WARN: SYSTEM POWERING OFF NOW
"""


class TestAutoPowerOff(BaseTestGeneral):

    def teardown(self):
        # Need to turn power back on after test so teardown can run properly
        self.power_on_uut()

    def set_auto_power_off_time_min(self):
        self.do_login_admin()
        self.touch_ui_object(self.po.home_screen.settings_button)
        self.touch_ui_object(self.po.settings_po.automatic_power_off_detail,
                             wait_for="NAME:SCRN_STG_POWEROFF",
                             test_step=True)
        # Brining up wheel repeats the screen load log message
        self.touch_ui_object(self.po.settings_po.time_until_turnoff,
                             wait_for="NAME:SCRN_STG_POWEROFF",
                             test_step=True)
        (left, top), (width, height) = self.po.settings_po.turnoff_wheel

        middle = left + (width // 2)
        bottom = top + height
        # Scroll to min: 1 hour (default is 18 hours), do scroll 2 times just in case
        for _ in range(2):
            self.drag(middle, top, offsety=height)
            self.sleep(ANIM_MIN_WAIT)

        # Waits are needed, otherwise touches get lost
        self.touch_ui_object(self.po.settings_po.turnoff_wheel_enter)
        self.sleep(ANIM_MIN_WAIT)
        self.touch_ui_object(self.po.settings_po.finish_button,
                             wait_for="EVENT:{SOURCE:GUI,ID:0,NAME:Confirm automatic turnoff",
                             test_step=True)
        self.sleep(ANIM_MIN_WAIT)
        self.touch_ui_object(self.po.settings_po.turnoff_modal_confirm,
                             wait_for=SETTINGS_SCREEN,
                             test_step=True)

    def test_auto_power_off(self):
        """
        Test that the instrument powers off automatically after a set period of inactivity.
        """

        self.log_start("Test auto power off", required_build_type="Release-CI")

        # Set auto power off time to 1 hour for testing
        self.set_auto_power_off_time_min()

        self.logging.info("Wait for low power mode (2 minutes)")
        low_power_log = self.wait_for_serial_output("LOG: [GUI] Start shutdownTimer with 3600 seconds",
                                                     timeout=130, test_step=True)
        assert "Power changed to low power mode" in low_power_log, "Expected low power mode log message not found"

        self.logging.info('Waiting until 59 more minutes elapse')
        self.sleep(59*60)

        self.logging.info('Waiting until 1 hour total reached +/- 1 min')
        power_off_log = self.wait_for_serial_output(WARN_SYSTEM_POWERING_OFF, timeout=120, test_step=True)

        # Check if the instrument is responding to serial (powered off, should not respond)
        self.sleep(5)
        log = self.wait_for_serial_output(OK_STATUS, wrapped_command = "INS MSG", test_step=False)
        assert log is False, "Expected no response from instrument"

        self.log_complete()
