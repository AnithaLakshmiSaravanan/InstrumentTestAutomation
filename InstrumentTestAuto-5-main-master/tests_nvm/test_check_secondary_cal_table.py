from __future__ import absolute_import
import re

from framework.test.base_constants import OK_STATUS, SPECTRO_STANDARD_CALIBRATION, ASSERTION_ERROR, OK_SPECIFIC, \
    ERROR_STATUS
from tests_magnet.base_test_magnet import BaseTestMagnet


BACKUP_FILEPATH = 'secondary_calibration_backup.txt'

DEFAULT_VERSION = 2
DEFAULT_MAGNET_NOT_SET = 4294967295  # This value is the maximum int and so considered 'not set'
DEFAULT_MAGNET_ADVANCE_STEPS = 0
DEFAULT_SPECTRO_FLUORO_CORR = 1.0
DEFAULT_SIZE = 81

PRINT_SECONDARY_CAL_VALS_CMD = "INS SECONDARY_CAL_VALUES_PRINT"
SECONDARY_CAL_PRINTED = " ,}}"
SET_SIZE_CMD = "SECONDARY_CAL_SET_SIZE"
ERROR_DATA_CHECK_FAILURE = "ERROR_CRITICAL_MCU_DATA_CHECK_FAILURE"


# Jama V5P2-SSYSVRF-7368
class TestSecondaryCalTable(BaseTestMagnet):
    version = int()
    size = int()
    magnet_home = int()
    magnet_engaged = int()
    magnet_advance_steps = int()
    spectro_calibration = dict()
    fluoro_corrs = list()
    backup = dict()

    @classmethod
    def setup_class(cls, **kwargs):
        super(TestSecondaryCalTable, cls).setup_class(disable_spectro_cal_init=True)
        cls.logging.info('*** setup_class: Read Secondary Calibration Values from the instrument')
        cls.read_secondary_cal_values()
        cls.logging.info('*** setup_class: Back up Secondary Calibration Values from the instrument')
        cls.backup_actual_calibration_values()
        cls.logging.info('*** setup_class: Reset Secondary Calibration table to default values')
        assert cls.reset_secondary_calibration_table(), ASSERTION_ERROR + "Reset secondary calibration table failed"
        cls.read_secondary_cal_values()

    @classmethod
    def teardown_class(cls, **kwargs):
        cls.logging.info('*** teardown_class: Restore Secondary Calibration table to original values')
        cls.restore_calibration()
        super(TestSecondaryCalTable, cls).teardown_class()

    def setup(self):
        pass

    def teardown(self):
        pass

    @classmethod
    def reset_secondary_calibration_table(cls):
        """
        Reset the secondary calibration table by setting its size to 0, then performing an auth check.
        :return: bool: True if the reset is successful.
        """
        cls.wait_for_serial_output(OK_SPECIFIC.format(SET_SIZE_CMD),
                                   error_condition=ERROR_DATA_CHECK_FAILURE,
                                   wrapped_command="INS {} 0".format(SET_SIZE_CMD))
        if cls.wait_for_serial_output("The additional MCU EEPROM data is being initialised",
                                      error_condition=ERROR_DATA_CHECK_FAILURE,
                                      wrapped_command="INS SECONDARY_CAL_AUTH_CHECK"):
            return True
        return False

    @classmethod
    def set_magnet_calibration(cls, home, engaged):
        """
        Set magnet engaged and home positions
        @param home: int: home position to set
        @param engaged: int: engaged position to set
        @return: bool: True if both set successfully
        """
        home_success = cls.magnet_set_home(home)
        engaged_success = cls.magnet_set_engaged(engaged)

        return home_success and engaged_success

    @classmethod
    def backup_actual_calibration_values(cls):
        """
        Save current calibration values so they can be restored after the test.
        :return: None
        """
        cls.backup = [TestSecondaryCalTable.version, TestSecondaryCalTable.magnet_home,
                      TestSecondaryCalTable.magnet_engaged, TestSecondaryCalTable.magnet_advance_steps,
                      TestSecondaryCalTable.spectro_calibration, TestSecondaryCalTable.fluoro_corrs,
                      TestSecondaryCalTable.size]

        cls.logging.info("*** Original calibration values: {}".format(cls.backup))

    @classmethod
    def restore_calibration(cls):
        errors = cls.set_secondary_cal_values(*cls.backup)
        cls.logging.info("*** Errors restoring calibration: {}".format(errors))
        if not errors:
            return True
        # If magnet values aren't restored, and no other errors, calibrate the magnet
        elif (len(errors) == 1) and ("Magnet home" in errors[0]):
            cls.magnet_self_calibrate()
            return True
        else:
            cls.reset_secondary_calibration_table()
            cls.magnet_self_calibrate()


    @classmethod
    def read_secondary_cal_values(cls):
        cls.logging.info('*** Read Secondary Calibration Values from the instrument')
        SECONDARY_CAL_VALUES_PATTERN = (
            r"EEPROM: Version: (?P<version>\d+), Size: (?P<size>\d+)\nMagnet:Engaged Position: "
            r"(?P<magengaged>[-\d]+), Home Position: (?P<maghome>[-\d]+), Engaged Advance Steps: "
            r"(?P<magparams>\d)\nSpectrometer: Tolerance: (?P<tolerance>[\d.]+), "
            r"Start Wavelength: (?P<start_wl>\d+), End Wavelength: (?P<end_wl>\d+), "
            r"Engaged Advance Steps: 0\nFluorophore: Factor 1: (?P<fluoro1>[\d.]+), "
            r"2: (?P<fluoro2>[\d.]+), 3: (?P<fluoro3>[\d.]+), 4: (?P<fluoro4>[\d.]+), "
            r"5: (?P<fluoro5>[\d.]+)")

        secondary_cal_print_log = cls.wait_for_serial_output(SECONDARY_CAL_PRINTED, test_step=True,
                                                             error_condition=ERROR_DATA_CHECK_FAILURE,
                                                             wrapped_command=PRINT_SECONDARY_CAL_VALS_CMD)

        match = re.search(SECONDARY_CAL_VALUES_PATTERN, secondary_cal_print_log)
        assert match, "{}Not all values were found in log: {}\n*** END LOG ***".format(ASSERTION_ERROR,
                                                                                       secondary_cal_print_log)

        TestSecondaryCalTable.spectro_calibration = {'START_WAVELENGTH': int(match.group("start_wl")),
                                                     'END_WAVELENGTH': int(match.group("end_wl")),
                                                     'TOLERANCE': float(match.group("tolerance"))}
        TestSecondaryCalTable.fluoro_corrs = [float(match.group("fluoro1")), float(match.group("fluoro2")),
                                              float(match.group("fluoro3")), float(match.group("fluoro4")),
                                              float(match.group("fluoro5"))]

        TestSecondaryCalTable.version = int(match.group("version"))
        TestSecondaryCalTable.size = int(match.group("size"))
        TestSecondaryCalTable.magnet_home = int(match.group("maghome"))
        TestSecondaryCalTable.magnet_engaged = int(match.group("magengaged"))
        TestSecondaryCalTable.magnet_advance_steps = int(match.group("magparams"))

    @classmethod
    def set_secondary_cal_values(cls, version, magnet_home, magnet_engaged, magnet_advance_steps, spectro_calibration,
                                 fluoro_corr_factors, size=None):
        """
        Set all the secondary calibration values.
        :param version: int: version to set
        :param magnet_home: int: magnet home position to set
        :param magnet_engaged: int: magnet engaged position to set
        :param magnet_advance_steps: int: magnet advance steps to set
        :param spectro_calibration: dict: spectrometer TOLERANCE (float), START WAVELENGTH (int) and
                                          END WAVELENGTH (int) to set
        :param fluoro_corr_factors: list(float): spectrometer fluorophore correction factors to set, in order. (1-5)
        :param size: int: size of the secondary calibration table to set
        :return: list(str): error strings if any errors, or empty list if successful
        """
        errors = list()
        if not cls.wait_for_serial_output(OK_STATUS, error_condition=ERROR_STATUS,
                                          wrapped_command="INS SECONDARY_CAL_SET_VERSION " + str(version)):
            errors.append("{}Secondary cal version {} was not set".format(ASSERTION_ERROR, version))

        if not cls.set_magnet_calibration(magnet_home, magnet_engaged):
            errors.append("{}Magnet home {} and/or engaged {} not set".format(ASSERTION_ERROR, magnet_home,
                                                                              magnet_engaged))

        if not cls.wait_for_serial_output(OK_STATUS, error_condition=ERROR_STATUS,
                                          wrapped_command="INS MAGPARAMS O " + str(magnet_advance_steps)):
            errors.append("{}Magnet advance steps {} not set".format(ASSERTION_ERROR, magnet_advance_steps))

        cls.set_spectro_calibration(spectro_calibration)

        for i, corr in enumerate(fluoro_corr_factors):
            if not cls.wait_for_serial_output(OK_STATUS, error_condition=ERROR_STATUS,
                                              wrapped_command="INS SPECTRO_SET_FLUORO_CORR {} {}".format(i + 1,
                                                                                                         corr)):
                errors.append("{}Fluoro corr {} {} not set".format(ASSERTION_ERROR, i, corr))

        if size:
            if not cls.wait_for_serial_output(OK_STATUS, error_condition=ERROR_STATUS,
                                              wrapped_command="INS {} {}".format(SET_SIZE_CMD, size)):
                errors.append("{}Secondary cal table size {} not set".format(ASSERTION_ERROR, size))

        return errors

    @classmethod
    def check_secondary_cal_vals(cls, version, size, magnet_home, magnet_engaged, magnet_advance_steps,
                                 spectro_calibration, fluoro_corr_factors):
        """
        Check the most recently read secondary calibration values match those provided.
        :param version: int: expected secondary calibration table version
        :param size: int: expected size of the secondary calibration table
        :param magnet_home: int: expected magnet home position
        :param magnet_engaged: int: expected magnet engaged position
        :param magnet_advance_steps: int: expected magnet advance steps / MAGPARAMS O value
        :param spectro_calibration: dict: expected spectro TOLERANCE (float), START WAVELENGTH (int) and END WAVELENGTH (int)
        :param fluoro_corr_factors: list(float): expected spectrometer fluorophore correction factors in order (1-5)
        :return: list(str): list of errors, or empty list if success
        """
        errors = list()
        actual_secondary_values = [TestSecondaryCalTable.version, TestSecondaryCalTable.size,
                                   TestSecondaryCalTable.magnet_home, TestSecondaryCalTable.magnet_engaged,
                                   TestSecondaryCalTable.magnet_advance_steps,
                                   TestSecondaryCalTable.spectro_calibration,
                                   TestSecondaryCalTable.fluoro_corrs]
        expected_secondary_values = [version, size, magnet_home, magnet_engaged, magnet_advance_steps,
                                     spectro_calibration, fluoro_corr_factors]

        for actual_value, expected_value in zip(actual_secondary_values, expected_secondary_values):
            if actual_value != expected_value:
                errors.append("{}Expected {} but got {}".format(ASSERTION_ERROR, expected_value, actual_value))

        return errors

    def test_magnet_control_parameters_default(self):
        self.log_start("V5P2-SSYSREQ-15486 Magnet params present")
        errors = list()
        if TestSecondaryCalTable.magnet_home != DEFAULT_MAGNET_NOT_SET:
            errors.append("{}Magnet home expected {} got {}".format(ASSERTION_ERROR, DEFAULT_MAGNET_NOT_SET,
                                                                    TestSecondaryCalTable.magnet_home))
        if TestSecondaryCalTable.magnet_engaged != DEFAULT_MAGNET_NOT_SET:
            errors.append(
                "{}Magnet engaged expected {}, got {}".format(ASSERTION_ERROR, DEFAULT_MAGNET_NOT_SET,
                                                              TestSecondaryCalTable.magnet_engaged))
        if int(TestSecondaryCalTable.magnet_advance_steps) != DEFAULT_MAGNET_ADVANCE_STEPS:
            errors.append("{}Magnet Advance Steps not at default value 0, got {}".format(ASSERTION_ERROR,
                                                                                         TestSecondaryCalTable.magnet_advance_steps))
        assert not errors, "{}".format(errors)

        self.log_complete()

    def test_fluorophore_correction_factors_present(self):
        self.log_start("V5P2-SSYSREQ-15489 & V5P2-SSYSREQ-15497 Fluoro correction factors present")
        for fluoro_correction in TestSecondaryCalTable.fluoro_corrs:
            assert float(fluoro_correction) == float(DEFAULT_SPECTRO_FLUORO_CORR), \
                ASSERTION_ERROR + "Fluoro correction factor not 1.0, got {}".format(fluoro_correction)

        self.log_complete()

    def test_version_default(self):
        self.log_start("V5P2-SSYSREQ-15490 Default version")
        assert DEFAULT_VERSION == TestSecondaryCalTable.version, (
            "{}Expected version {}, got {}".format(ASSERTION_ERROR, DEFAULT_VERSION, TestSecondaryCalTable.version))
        self.log_complete()

    def test_data_size_default(self):
        self.log_start("V5P2-SSYSREQ-15491 Default size")
        assert DEFAULT_SIZE == TestSecondaryCalTable.size, (
            "{}Expected size {}, got {}".format(ASSERTION_ERROR, DEFAULT_SIZE, TestSecondaryCalTable.size))
        self.log_complete()

    def test_self_test_wavelength_defaults(self):
        self.log_start("V5P2-SSYSREQ-15487 & V5P2-SSYSREQ-15498 Default spectro self test wavelengths")

        assert SPECTRO_STANDARD_CALIBRATION['START_WAVELENGTH'] == TestSecondaryCalTable.spectro_calibration[
            'START_WAVELENGTH'], \
            "{}Expected start wavelength {}, got {}".format(ASSERTION_ERROR,
                                                            SPECTRO_STANDARD_CALIBRATION['START_WAVELENGTH'],
                                                            TestSecondaryCalTable.spectro_calibration[
                                                                'START_WAVELENGTH'])

        assert SPECTRO_STANDARD_CALIBRATION['END_WAVELENGTH'] == TestSecondaryCalTable.spectro_calibration[
            'END_WAVELENGTH'], \
            "{}Expected end wavelength {}, got {}".format(ASSERTION_ERROR,
                                                          SPECTRO_STANDARD_CALIBRATION['END_WAVELENGTH'],
                                                          TestSecondaryCalTable.spectro_calibration['END_WAVELENGTH'])

        self.log_complete()

    def test_self_test_tolerance_default(self):
        self.log_start("V5P2-SSYSREQ-15488 & V5P2-SSYSREQ-15499 default spectro self test tolerance")
        assert float(SPECTRO_STANDARD_CALIBRATION['TOLERANCE']) == float(
            TestSecondaryCalTable.spectro_calibration['TOLERANCE']), \
            "{}Expected tolerance {}, got {}".format(ASSERTION_ERROR, SPECTRO_STANDARD_CALIBRATION['TOLERANCE'],
                                                     TestSecondaryCalTable.spectro_calibration['TOLERANCE'])

        self.log_complete()

    def test_x_data_size(self):
        self.log_start("V5P2-SSYSREQ-15492 Data Size XOR stored in EEPROM")
        data_size_xor = int(DEFAULT_SIZE) ^ 0xDEFACED
        # Response provides this as 0xDEFACBC so need to uppercase the last 7 characters
        data_size_str = "0x" + str(hex(data_size_xor))[2:].upper()
        self.wait_for_serial_output(
            "TYPE:EEPROM_READ, STATUS:OK_STATUS, PAYLOAD:{{offset:580, value:{!s}".format(data_size_str),
            wrapped_command="INS EEPROM_READ 580", test_step=True)
        self.log_complete()

    # Run this last so no need to restore values after each test
    def test_z_modified_secondary_cal_vals(self):
        self.log_start("Populate different values to the secondary cal table & verify different values printed")
        dummy_version = 123
        dummy_magnet_home = 5331833
        dummy_magnet_engaged = 11826404
        dummy_magnet_advance_steps = 3
        dummy_spectro_fluoro_corrs = [0.5, 0.6, 0.7, 0.8, 0.9]
        dummy_spectro_st = {
            "START_WAVELENGTH": 450,
            "END_WAVELENGTH": 850,
            "TOLERANCE": 0.20
        }
        errors = self.set_secondary_cal_values(dummy_version, dummy_magnet_home, dummy_magnet_engaged,
                                               dummy_magnet_advance_steps, dummy_spectro_st,
                                               dummy_spectro_fluoro_corrs)
        assert not errors, "{}".format(errors)

        self.read_secondary_cal_values()

        errors = self.check_secondary_cal_vals(dummy_version, DEFAULT_SIZE, dummy_magnet_home, dummy_magnet_engaged,
                                               dummy_magnet_advance_steps, dummy_spectro_st, dummy_spectro_fluoro_corrs)
        assert not errors, "{} {}".format(ASSERTION_ERROR, errors)

        self.log_complete()
