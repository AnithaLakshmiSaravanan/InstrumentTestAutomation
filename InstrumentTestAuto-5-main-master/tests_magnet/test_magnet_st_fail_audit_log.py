from __future__ import absolute_import

from framework.config.ui_strings import UI_STRINGS
from tests_magnet.base_test_magnet import BaseTestMagnet

AUDITLOG_CHECKLIST = [
    ("ERROR_MAGNET_MOTOR_SELF_TESTS_FAILED | Self-Tests results: OHCT 0, PIEZO 1, SPECTRO 0 , MAGNET 2, HEATER 0",
     "Did not see overall self-test failure in audit log"),
    ("ERROR_MAGNET_MOTOR_SELF_TESTS_FAILED | MagnetST: FAIL while moving away. Current pos",
     "Did not see Magnet Fail message with direction and position in audit log"),
    ("OK_STATUS | MAGNET_SELF_TEST START", "Magnet self test start not in audit log"),
    ("INFO | Unit powered up and initialised.", "Did not see startup message in audit log"),
]


class TestMagnetFailSTAuditLog(BaseTestMagnet):

    def test_magnet_fail_self_test_audit_log(self):
        self.log_start("Check magnet self-test failed recorded in audit log", "Release-CI")


        new_home = 5400000
        new_engaged = 5418400

        # NB have to wipe engaged first, then home, due to rules
        self.magnet_set_engaged(new_engaged)
        self.magnet_set_home(new_home)
        assert self.magnet_get_home() == new_home, "Written value and getter do not agree on home position"
        assert self.magnet_get_engaged() == new_engaged, "Written value and getter do not agree on engaged position"

        restart_log = self.restart_uut()
        self.logging.info("Restart log: {}".format(restart_log))
        assert (UI_STRINGS.SELFTEST_ERROR_GUI
                in restart_log), "Expected testing to be disabled after failed startup"

        self.auditlog_checklist(AUDITLOG_CHECKLIST)

        self.log_complete()
