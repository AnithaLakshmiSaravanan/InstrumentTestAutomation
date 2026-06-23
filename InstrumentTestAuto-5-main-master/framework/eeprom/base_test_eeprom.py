from framework.assay_general.base_test_general import BaseTestGeneral
from framework.eeprom.eeprom import EEPROM, PLAQUE_CAL
from framework.test.base_constants import OK_STATUS

RESTORE_BIAS_TO = 1.00


class BaseTestEeprom(BaseTestGeneral):
    restart_log = None

    @classmethod
    def setup_class(cls, **kwargs):
        super(BaseTestEeprom, cls).setup_class(**kwargs)
        cls.restart_log = ""
        cls.reference_plaquecal, cls.reference_meandiff, cls.reference_bias = (
            cls._retrieve_plaque_cal_mean_diff_bias(cls.powerup_serial))
        cls.logging.info("Original meandiff: {}".format(cls.reference_meandiff))
        cls.eeprom = EEPROM()
        cls.eeprom.read_ins_primary_cal()

    @classmethod
    def teardown_class(cls, **kwargs):
        cls.restore_bias()
        super(BaseTestEeprom, cls).teardown_class(**kwargs)

    @classmethod
    def calc_new_calibration(cls, target_bias):
        return int(cls.reference_meandiff / target_bias)

    @classmethod
    def recalibrate_target_bias(cls, new_bias_target):
        cls.eeprom.set(PLAQUE_CAL, cls.calc_new_calibration(new_bias_target))
        cls.eeprom.write_ins_primary_cal()

    @classmethod
    def restore_bias(cls, restore_setting=RESTORE_BIAS_TO):
        cls.logging.info("Set calibration so that bias is back to good value")
        cls.eeprom.read_ins_primary_cal()
        cls.recalibrate_target_bias(restore_setting)

    def get_new_bias_from_restart(self):
        self.restart_log = self.restart_uut()
        _, _, bias = self._retrieve_plaque_cal_mean_diff_bias(self.restart_log)
        return bias

    def refresh_calibration_from_eeprom(self):
        return self.wait_for_serial_output(OK_STATUS,
                                           test_step=True,
                                           wrapped_command="INS OPTICAL_CAL_VALUES_REFRESH")
