from __future__ import absolute_import
import re

from framework.config.ui_strings import UI_STRINGS
from framework.assay_general.constants import GENERAL_USER_PWD, PATIENT_DETAIL_SCREEN
from framework.test.base_constants import OK_STATUS, ASSERTION_ERROR, OK_SPECIFIC, ERROR_STATUS
from tests_magnet.base_test_magnet import BaseTestMagnet


ERROR_DATA_CHECK_FAILURE = "ERROR_CRITICAL_MCU_DATA_CHECK_FAILURE"

# Jama V5P2-SSYSVRF-16636
class TestCorruptSecondaryCalTable(BaseTestMagnet):
    backup = str()

    @classmethod
    def setup_class(cls, **kwargs):
        super(TestCorruptSecondaryCalTable, cls).setup_class(disable_spectro_cal_init=True)
        cls.logging.info('*** setup_class: Back up Secondary Calibration Values from the instrument')
        cls.backup_actual_calibration_values()

    @classmethod
    def teardown_class(cls, **kwargs):
        cls.logging.info("*** teardown_class recover rig")
        assert cls.recover_rig(), ASSERTION_ERROR + ("#####################################################\n"
                                                     "#####################################################\n"
                                                     "          RIG IS BROKEN - RECOVERY FAILED\n"
                                                     "#####################################################\n"
                                                     "#####################################################")
        cls.logging.info("*** teardown_class restore original calibration values")
        cls.restore_actual_calibration_values()
        super(TestCorruptSecondaryCalTable, cls).teardown_class()

    def setup(self):
        pass  # Not required

    def teardown(self):
        pass  # Not required

    @classmethod
    def recover_rig(cls):
        """
        Recover the rig by resetting the secondary cal table.  Retry if it fails the first time.
        :return: bool: False if recovery failed
        """
        retry = True
        while retry:
            retry = False
            cls.wait_for_serial_output(OK_SPECIFIC.format("SECONDARY_CAL_RESET_DEFAULT"),
                                       wrapped_command="INS SECONDARY_CAL_RESET_DEFAULT")
            cls.wait_for_serial_output(OK_SPECIFIC.format("SECONDARY_CAL_SET_SIZE"),
                                       error_condition=ERROR_DATA_CHECK_FAILURE,
                                       wrapped_command="INS SECONDARY_CAL_SET_SIZE 0")
            cls.wait_for_serial_output("The additional MCU EEPROM data is being initialised",
                                       error_condition=ERROR_DATA_CHECK_FAILURE,
                                       wrapped_command="INS SECONDARY_CAL_AUTH_CHECK")
            startup_log = cls.restart_uut()
            if "CRITICAL: The MCU EEPROM data FAILED the hash check" not in startup_log:
                return True

        return False

    @classmethod
    def get_response_payload(cls, command):
        PAYLOAD_DATA_PATTERN = r'RSP.*PAYLOAD\:\{.*=\s(.*)\}}.*'
        response = cls.wait_for_serial_output(OK_STATUS, timeout=10, test_step=True, error_condition=ERROR_STATUS,
                                              wrapped_command=command)

        assert response, 'ERROR: cannot get backup calibration parameter'

        payload_data = re.search(PAYLOAD_DATA_PATTERN, response)

        assert payload_data is not None, 'ERROR: cannot get response payload data for command: ' + command

        cls.logging.info('PAYLOAD: ' + str(payload_data.group(1)))
        return payload_data.group(1)

    @classmethod
    def backup_actual_calibration_values(cls):
        version = cls.get_response_payload('INS SECONDARY_CAL_GET_VERSION')
        maghome = cls.get_response_payload('INS MAGHOME G')
        magengaged = cls.get_response_payload('INS MAGENGAGED G')
        magparams = cls.get_response_payload('INS MAGPARAMS O')
        tolerance = cls.get_response_payload('INS SPECTRO_SELF_TEST_GET_TOLERANCE')
        start_wavelength = cls.get_response_payload('INS SPECTRO_SELF_TEST_GET_START_WAVELENGTH')
        end_wavelength = cls.get_response_payload('INS SPECTRO_SELF_TEST_GET_END_WAVELENGTH')
        fluoro_corr_1 = cls.get_response_payload('INS SPECTRO_GET_FLUORO_CORR 1')
        fluoro_corr_2 = cls.get_response_payload('INS SPECTRO_GET_FLUORO_CORR 2')
        fluoro_corr_3 = cls.get_response_payload('INS SPECTRO_GET_FLUORO_CORR 3')
        fluoro_corr_4 = cls.get_response_payload('INS SPECTRO_GET_FLUORO_CORR 4')
        fluoro_corr_5 = cls.get_response_payload('INS SPECTRO_GET_FLUORO_CORR 5')
        size = cls.get_response_payload('INS SECONDARY_CAL_GET_SIZE')

        cls.backup = version + '\n' + maghome + '\n' + magengaged + '\n' + magparams + '\n' + tolerance + '\n' + \
            start_wavelength + '\n' + end_wavelength + '\n' + fluoro_corr_1 + '\n' + fluoro_corr_2 + '\n' + \
            fluoro_corr_3 + '\n' + fluoro_corr_4 + '\n' + fluoro_corr_5 + '\n' + size + '\n'

    @classmethod
    def restore_actual_calibration_values(cls):
        restore_magnet_success = True
        values = cls.backup.splitlines()
        cls.wait_for_serial_output(OK_STATUS, error_condition=ERROR_STATUS,
                                   wrapped_command="INS SECONDARY_CAL_SET_VERSION " + values[0])
        if not cls.wait_for_serial_output(OK_STATUS, error_condition=ERROR_STATUS,
                                          wrapped_command="INS MAGHOME S " + values[1]):
            restore_magnet_success = False
        if not cls.wait_for_serial_output(OK_STATUS, error_condition=ERROR_STATUS,
                                          wrapped_command="INS MAGENGAGED S " + values[2]):
            restore_magnet_success = False
        cls.wait_for_serial_output(OK_STATUS, error_condition=ERROR_STATUS,
                                   wrapped_command="INS MAGPARAMS O " + values[3])
        cls.wait_for_serial_output(OK_STATUS, error_condition=ERROR_STATUS,
                                   wrapped_command="INS SPECTRO_SELF_TEST_SET_TOLERANCE " + values[4])
        cls.wait_for_serial_output(OK_STATUS, error_condition=ERROR_STATUS,
                                   wrapped_command="INS SPECTRO_SELF_TEST_SET_END_WAVELENGTH " + values[6])
        cls.wait_for_serial_output(OK_STATUS, error_condition=ERROR_STATUS,
                                   wrapped_command="INS SPECTRO_SELF_TEST_SET_START_WAVELENGTH " + values[5])
        cls.wait_for_serial_output(OK_STATUS, error_condition=ERROR_STATUS,
                                   wrapped_command="INS SPECTRO_SET_FLUORO_CORR 1 " + values[7])
        cls.wait_for_serial_output(OK_STATUS, error_condition=ERROR_STATUS,
                                   wrapped_command="INS SPECTRO_SET_FLUORO_CORR 2 " + values[8])
        cls.wait_for_serial_output(OK_STATUS, error_condition=ERROR_STATUS,
                                   wrapped_command="INS SPECTRO_SET_FLUORO_CORR 3 " + values[9])
        cls.wait_for_serial_output(OK_STATUS, error_condition=ERROR_STATUS,
                                   wrapped_command="INS SPECTRO_SET_FLUORO_CORR 4 " + values[10])
        cls.wait_for_serial_output(OK_STATUS, error_condition=ERROR_STATUS,
                                   wrapped_command="INS SPECTRO_SET_FLUORO_CORR 5 " + values[11])
        cls.wait_for_serial_output(OK_STATUS, error_condition=ERROR_STATUS,
                                   wrapped_command="INS SECONDARY_CAL_SET_SIZE " + values[12])

        if not restore_magnet_success:
            cls.magnet_self_calibrate()

    def corrupt_secondary_calibration_table(self):
        self.cmd_response = self.wait_for_serial_output(OK_STATUS, timeout=10, test_step=True,
                                                        wrapped_command="INS SECONDARY_CAL_CORRUPT")

    def test_auth_check(self):
        self.log_start("Verify auth check succeeds on non-corrupt secondary calibration table")
        self.wait_for_serial_output(OK_STATUS, test_step=True,
                                    error_condition=ERROR_DATA_CHECK_FAILURE,
                                    wrapped_command="INS SECONDARY_CAL_AUTH_CHECK")
        self.log_complete()

    def test_corrupt_secondary_cal_table(self):
        self.log_start("Corrupt the secondary calibration table & verify testing is disabled", "Release-CI")

        self.corrupt_secondary_calibration_table()
        startup_log = self.restart_uut()

        assert "CRITICAL: The MCU EEPROM data FAILED the hash check" in startup_log, (
                ASSERTION_ERROR + "hash check fail message not seen in console")
        assert "WARN: Unable to validate critical Mcu data from EEPROM" in startup_log, (
                ASSERTION_ERROR + "unable to validate EEPROM message not seen in console")
        assert UI_STRINGS.SELFTEST_ERROR_GUI in startup_log, ASSERTION_ERROR + "error 115 not presented at power on"

        self.do_login(GENERAL_USER_PWD)
        touch_patient_test_log = self.touch_ui_object(self.po.home_screen.patient_test_button,
                                                      wait_for=PATIENT_DETAIL_SCREEN, timeout=5)
        assert not touch_patient_test_log, ASSERTION_ERROR + "Patient test button was unexpectedly enabled."

        self.log_complete()
