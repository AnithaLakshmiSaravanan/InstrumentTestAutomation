from framework.config.ui_strings import UI_STRINGS
from framework.assay_general.Optical_Cal_Values import OpticalCalValues
from framework.assay_general.base_test_general import BaseTestGeneral
from framework.assay_general.constants import GENERAL_USER_PWD, OK_STATUS, PATIENT_DETAIL_SCREEN
from framework.test.base_constants import ASSERTION_ERROR

SET_OPTICAL_CAL_VALUES_CMD = "INS OPTICAL_CAL_VALUES_SET 0 0 {}"
class TestOpticalCalCorrupted(BaseTestGeneral):
    @classmethod
    def setup_class(cls, **kwargs):
        cls.logging.info("*** Setup Class: Corrupt optical_cal_values by changing eeprom version")
        super(TestOpticalCalCorrupted, cls).setup_class(**kwargs)

        # Corrupt the optical cal data
        optical_calibration = OpticalCalValues()
        optical_calibration.read_opt_cal_values()
        cls.original_eeprom_version = optical_calibration.device_eeprom_version
        bad_eeprom_version = cls.original_eeprom_version + 1
        cls.wait_for_serial_output(OK_STATUS,
                                   # params are byte offset, int/float (0/1), value
                                   wrapped_command=SET_OPTICAL_CAL_VALUES_CMD.format(bad_eeprom_version))

    @classmethod
    def teardown_class(cls, **kwargs):
        cls.logging.info("*** Teardown Class: restore optical_cal_values eeprom version")
        cls.wait_for_serial_output(OK_STATUS, wrapped_command=SET_OPTICAL_CAL_VALUES_CMD.format(
                                                cls.original_eeprom_version))
        cls.wait_for_serial_output(OK_STATUS, wrapped_command="INS OPTICAL_CAL_VALUES_REFRESH")

        super(TestOpticalCalCorrupted, cls).teardown_class(**kwargs)

    def setup(self):
        pass

    def teardown(self):
        pass

    def test_opt_cal_corrupted(self):
        # Release-CI required as debug doesn't give 115 error
        self.log_start("Optical calibration in EEPROM is corrupted so testing disabled err 115", "Release-CI")
        startup_log = self.restart_uut()
        startup_log_checks = [
            ("ERROR: MCU EEPROM DATA CORRUPT. Error code: 4201", "Error 4201 not found in console log"),
            (UI_STRINGS.SELFTEST_ERROR_GUI, "Error 115 modal not found in console log"),
            ("WARN: The MCU EEPROM optics cal data FAILED the hash check - default table being used",
             "EEPROM hash check fail not found in console log")
        ]
        # Method is called auditlog_checklist, but we pass in the console log to check for console messages
        self.auditlog_checklist(startup_log_checks, audit_log=startup_log.splitlines())
        # This call checks the audit log
        self.auditlog_checklist([("ERROR_CRITICAL_MCU_DATA_CHECK_FAILURE | MCU EEPROM DATA CORRUPT",
                                  "EEPROM data corrupt message not found in audit log")])

        self.do_login(GENERAL_USER_PWD)
        touch_patient_test_log = self.touch_ui_object(self.po.home_screen.patient_test_button,
                                                      wait_for=PATIENT_DETAIL_SCREEN)
        assert not touch_patient_test_log, ASSERTION_ERROR + "Patient test button was enabled"

        self.log_complete()
