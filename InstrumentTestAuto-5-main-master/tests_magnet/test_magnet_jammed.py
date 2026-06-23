from __future__ import absolute_import
from framework.helpers.helpers import FreyaOutputError
from framework.test.base_constants import TEST_START, TEST_COMPLETE
from tests_magnet.base_test_magnet import BaseTestMagnet


class TestMagnetJam(BaseTestMagnet):

    def teardown(self):
        try:
            self.magnet_engage()
        except FreyaOutputError:
            self.force_recalibrate()

    def test_magnet_jam(self):
        title = "Check magnet jamming error"
        self.logging.info(TEST_START + title)

        try:
            self.magnet_engage()
        except FreyaOutputError:
            self.force_recalibrate()

        initial_engaged_pos = self.magnet_get_engaged()
        initial_home_pos = self.magnet_get_home()
        self.magnet_set_home(initial_home_pos - 1000000)
        # We only check the home move as engaged move can sometimes give jammed,
        # but sometimes gives "below calibration" instead so just check the reliable one to avoid a flaky test
        self.magnet_home(expect_error="ERROR_CODE:ERROR_MOTOR_JAMMED")

        # Force recalibration
        self.force_recalibrate()

        self.logging.info(TEST_COMPLETE + title)
