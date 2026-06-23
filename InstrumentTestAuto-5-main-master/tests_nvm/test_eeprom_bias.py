from framework.config.ui_strings import UI_STRINGS
from framework.eeprom.base_test_eeprom import BaseTestEeprom

from framework.eeprom.eeprom import PLAQUE_CAL
from framework.test.base_constants import TEST_STEP, WARMUP_MSG

RESTORE_BIAS_TO = 1.00
LOW_BIAS_TARGET = 0.8


class TestEepromBias(BaseTestEeprom):

    def setup(self):
        # Confirm that python and instrument agree on a good checksum
        checksum = self.eeprom.update_byte_data_and_calculate_checksum()
        self.logging.info("Calculated checksum: {}".format(self.eeprom.ba_hex(checksum)))
        assert checksum == self.eeprom.checksum, "Issue with test-calculated EEPROM checksum calculation: aborting test"
        # Recover if plaque cal is zero
        if self.reference_plaquecal == 0:
            self.eeprom.set(PLAQUE_CAL, 25734)
            self.eeprom.write_ins_primary_cal()

    def test_eeprom_bias(self):
        self.log_start("EEPROM read/write/checksum check and bias modification impacting Spectro POST",
                       "Release-CI")

        self.recalibrate_target_bias(LOW_BIAS_TARGET)

        new_bias = self.get_new_bias_from_restart()
        assert new_bias < 0.85, "Expect bias to be below 0.85"
        # Verifies V5P2-SSYSREQ-15529:
        assert UI_STRINGS.SELFTEST_ERROR_GUI in self.restart_log, "Expected self test error due to low bias"
        # Verifies V5P2-SSYSREQ-20637:
        assert ", SPECTRO 2" in self.restart_log, "Expected spectrometer self test to fail"
        self.logging.info(TEST_STEP + "Check that patient and QC tests are disabled")
        self.do_login_admin()
        self._wait_for_home_screen()
        assert not self._select_patient_test_from_home_screen(), "Expected patient test to be disabled"
        assert not self._select_qc_test_from_home_screen(), "Expected QC test to be disabled"

        self.restore_bias()
        new_bias = self.get_new_bias_from_restart()
        assert 0.95 <= new_bias <= 1.05, "Expected bias to be between 0.95 and 1.05"
        assert UI_STRINGS.SELFTEST_ERROR_GUI not in self.restart_log, "Expected testing to be disabled due to low bias"
        # Verifies V5P2-SSYSREQ-20636:
        assert ", SPECTRO 1" in self.restart_log, "Expected spectrometer self test to pass"
        assert WARMUP_MSG not in self.restart_log, "Expected no warmup to occur"
        self.logging.info(TEST_STEP + "Check that patient and QC tests are enabled")
        self.do_login_admin()
        self._wait_for_home_screen()
        self._select_and_cancel_patient_test()
        assert self._select_qc_test_from_home_screen(), "Expected QC test to be enabled"

        self.log_complete()
