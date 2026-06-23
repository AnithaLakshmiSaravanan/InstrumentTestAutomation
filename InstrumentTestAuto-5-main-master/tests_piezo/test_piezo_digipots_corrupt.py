from __future__ import absolute_import

from framework.assay_general.base_test_general import BaseTestGeneral
from framework.config.ui_strings import UI_STRINGS
from framework.test.base_constants import OK_STATUS


class TestPiezoDigipotCorruption(BaseTestGeneral):

    def setup(self):
        self.stored_values = self.get_digipot_values()
        self.logging.info("Saving original piezo calibration: {}".format(self.stored_values))

    def teardown(self):
        self.logging.info("Restoring original piezo calibration")
        self.set_digipot_values(self.stored_values)
        restored_values = self.get_digipot_values()
        self.logging.info("Restored original piezo calibration: {}".format(restored_values))

    def corrupt_and_restart(self, digipot):
        """ Corrupt specified digipot, restart and check logs for errors
            then un-corrupt, restart and check logs for no errors
            @param digipot: int: 0|1 digipot to corrupt
            @return None
        """
        self.logging.info("Corrupting digipot {}".format(digipot))
        self.wait_for_serial_output(OK_STATUS,
                                    wrapped_command="INS PCV_CORRUPT {}".format(digipot))
        log = self.restart_uut()
        assert "ERROR: PIEZO Calibration Digipot read failure: 1018" in log, \
            "Expected digipot read failure"
        assert "ERROR: PIEZO CALIBRATION DATA CORRUPT. Error code: 1905" in log, \
            "Expected Piezo corruption detection"
        assert UI_STRINGS.SELFTEST_ERROR_GUI in log, "Expected 115 error"

        # restore pot
        self.set_digival(digipot, 255, 255)

        log = self.restart_uut()
        assert "ERROR: PIEZO Calibration Digipot read failure: 1018" not in log, \
            "UnExpected digipot read failure"
        assert "ERROR: PIEZO CALIBRATION DATA CORRUPT. Error code: 1905" not in log, \
            "UnExpected Piezo corruption detection"
        assert UI_STRINGS.SELFTEST_ERROR_GUI not in log, "Unexpected 115 error"

    def test_piezo_digipot_corruption(self):
        title = "Check corruption of piezo calibration is detected"
        self.log_start(title, required_build_type="Release-CI")

        # Set new values on digipots (all voltages 5.0)
        self.set_digival(0, 255, 255)
        self.set_digival(1, 255, 255)

        self.corrupt_and_restart(0)
        self.corrupt_and_restart(1)

        # Original values are restored in the teardown

        self.log_complete()
