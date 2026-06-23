from __future__ import absolute_import
import datetime

from parameterized import parameterized

from framework.config.ui_strings import UI_STRINGS
from framework.password.base_test_password import BaseTestPassword
from framework.test.base_constants import ANIM_MIN_WAIT, VALID_PRAC

# Date calculations need to be done AT RUNTIME, not when pytest first launched, so made lambda functions
WHEN_ARE_WE_GOING = [
    ("Change time to simulate passing of a week",
     lambda: datetime.datetime.now() + datetime.timedelta(days=7, hours=1)),
    ("Change time to simulate complete power loss and check password reset codes",
     lambda: datetime.datetime(year=2000, month=1, day=1)),
    ("Change time to half an hour ago",
     lambda: datetime.datetime.now() - datetime.timedelta(minutes=30)),
]

class TestPwdRstTimeTravel(BaseTestPassword):

    def setup(self):
        self.orig_time = self.get_instrument_time()

    def teardown(self):
        self.restore_time()

    def restore_time(self):
        self.logging.info("Back to the future")
        self.set_instrument_time(datetime.datetime.now())
        restored_time = self.get_instrument_time()
        self.logging.info("Original time {}".format(self.orig_time))
        self.logging.info("Time now {}".format(restored_time))

    @parameterized.expand(WHEN_ARE_WE_GOING)
    def test_pwdrst_timetravel(self, title, when_fn):
        self.log_start(title, "Release-CI")

        self.logging.info("Generate code")
        prac = self.generate_reset_code()
        self.logging.info("Time travel")
        self.set_instrument_time(when_fn())

        self.logging.info("Try code")
        log = self.do_login(prac, expected_msg=UI_STRINGS.OUT_OF_DATE_PRAC)
        assert log, "Expected to get reset code invalid message"
        self.sleep(ANIM_MIN_WAIT)
        self.touch_ui_object(self.po.login.ok_button_expiredcode)
        self.sleep(ANIM_MIN_WAIT)

        # Restore time and wait a little
        self.restore_time()
        self.sleep(10)
        log = self.do_login(prac, expected_msg=VALID_PRAC)
        assert log, "Expected PRAC code to be accepted"
        # Go back to login
        self.cancel_and_discard()

        self.log_complete()
