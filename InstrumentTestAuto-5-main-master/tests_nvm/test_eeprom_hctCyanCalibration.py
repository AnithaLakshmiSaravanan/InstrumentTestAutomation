from framework.config.ui_strings import UI_STRINGS
from framework.eeprom.base_test_eeprom import BaseTestEeprom
from framework.eeprom.eeprom import EEPROM
from framework.test.base_constants import TEST_STEP

MAX_VAL = 'HCT Cyan Calibration  Value Max'
MIN_VAL = 'HCT Cyan Calibration  Value Min'

STANDARD_CYAN_MAX = 1.1
STANDARD_CYAN_MIN = 0.5

class TestEepromCyanCalibration(BaseTestEeprom):

    @classmethod
    def setup_class(cls, **kwargs):
        super(BaseTestEeprom, cls).setup_class(**kwargs)
        cls.eeprom = EEPROM()
        cls.eeprom.read_ins_primary_cal()

    @classmethod
    def recover_ohct_cal(cls):
        cls.eeprom.set(MAX_VAL, STANDARD_CYAN_MAX)
        cls.eeprom.set(MIN_VAL, STANDARD_CYAN_MIN)
        cls.eeprom.write_ins_primary_cal()

    @classmethod
    def teardown_class(cls, **kwargs):
        cls.recover_ohct_cal()
        super(BaseTestEeprom, cls).teardown_class(**kwargs)

    def run_unfilled_lot_file(self, lot_file, assay, sample_type):
        """
        RuUn a lot file that doesn't have a FILL
        @param lot_file: str: path to lot file
        @param assay: str: assay name
        @param sample_type: str: sample type
        @return: str: log
        """
        assert self.overwrite_and_program_new_lot_file(lct_file_path=lot_file)
        self.do_login_user()
        self._select_patient_test_from_home_screen()
        self._add_patient_details()
        self._open_door_and_insert_strip(scan_lot_file=True)
        self._select_sample_type(assay=assay, sample_type=sample_type)
        log = self.wait_for_serial_output(UI_STRINGS.ERROR_TEST_OPERATION_GUI)
        self.remove_strip_and_close_door()
        return log

    def test_eeprom_cyan_cal(self):
        self.log_start("EEPROM Cyan Calibration inducing HCT POST fail",
                       "Release-CI")

        self.logging.info("Writing Cyan cal values {} and {}".format(STANDARD_CYAN_MAX / 10.0,
                                                                  STANDARD_CYAN_MIN / 10.0))
        self.eeprom.set(MAX_VAL, STANDARD_CYAN_MAX / 10.0)
        self.eeprom.set(MIN_VAL, STANDARD_CYAN_MIN / 10.0)
        self.eeprom.write_ins_primary_cal()

        # This lot file just runs the OHCT command with its 5th argument set to check reading against calibration
        # values, we expect it to fail
        log = self.run_unfilled_lot_file(lot_file='dry_lcfs/ohct_blank_check.lct',
                                         assay='generic2',
                                         sample_type='top',
                                         )
        assert "ERROR: ErrorCode=2108 (ERROR_OPTICAL_HCT_BLANK_OUT_OF_RANGE)" in log, "Expected 2108 error"

        log = self.restart_uut()
        assert "EVENT:{SOURCE:INS,ID:129,NAME:XMSG_OHCT_ST_FAIL, PAYLOAD:{CyanResult: OHCT_ST_FAIL" in log,\
            "Expected self test fail due to bad Cyan calibration"
        assert UI_STRINGS.SELFTEST_ERROR_GUI in log, "Expected 115 error on screen"

        self.logging.info(TEST_STEP + "Check that patient and QC tests are disabled")
        self.do_login_admin()
        self._wait_for_home_screen()
        assert not self._select_patient_test_from_home_screen(), "Expected patient test to be disabled"
        assert not self._select_qc_test_from_home_screen(), "Expected QC test to be disabled"

        self.log_complete()
