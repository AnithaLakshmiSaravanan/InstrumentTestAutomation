from __future__ import absolute_import
from tests_magnet.base_test_magnet import BaseTestMagnet

SUCCESSFUL_SELF_TEST = "Self-Tests results: OHCT 1, PIEZO 1, SPECTRO 1 , MAGNET 1, HEATER 1"


class TestMagnetCalibration(BaseTestMagnet):

    def test_magnet_calibration(self):
        self.log_start("Check magnet calibration can be set, get and self-calibrated", "Release-CI")

        new_home = 6198728
        new_engaged = 6598728

        self.magnet_set_home(new_home)
        assert self.magnet_get_home() == new_home, "Read back magnet home position did not give value just set"
        self.magnet_set_engaged(new_engaged)
        assert self.magnet_get_engaged() == new_engaged, "Read back magnet engaged position did not give value just set"

        self.magnet_self_calibrate()
        restart_log = self.restart_uut()

        assert SUCCESSFUL_SELF_TEST in restart_log, "Restart after magnet self-calibrate failed"

        self.logging.info("Audit log: {}".format(self.read_auditlog_file()))

        self.log_complete()
