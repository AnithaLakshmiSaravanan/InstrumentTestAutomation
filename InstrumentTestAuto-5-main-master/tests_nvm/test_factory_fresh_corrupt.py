from framework.assay_general.base_test_general import BaseTestGeneral
from framework.assay_general.constants import GENERAL_USER_PWD, PATIENT_DETAIL_SCREEN
from framework.config.ui_strings import UI_STRINGS
from framework.eeprom.eeprom import EEPROM
from framework.test.base_constants import ASSERTION_ERROR

FACTORY_FRESH_CORRUPT = 0xDEAD
BOOTED_VALUE = 0xb007ed
FACTORY_FLAG_ID ='Factory Fresh Indicator Flag'

class TestFactoryFreshCorrupt(BaseTestGeneral):

    def setup(self):
        self.eeprom = EEPROM()

    def teardown(self):
        # Recover corrupted value back to normal
        self.eeprom.direct_set(FACTORY_FLAG_ID, BOOTED_VALUE)

    def test_factory_fresh_corrupt(self):
        self.log_start("Check factory fresh value corrupted gives boot error")

        self.eeprom.direct_set(FACTORY_FLAG_ID, FACTORY_FRESH_CORRUPT)

        log = self.restart_uut()
        assert UI_STRINGS.SELFTEST_ERROR_GUI in log, \
            "Expected disabled test error on startup"
        assert "WARN: McuEepromIfFreshFactoryBootInitialiseTheStickies failed, error: 4601" in log, \
            "Expected error detail code 4601 at startup"

        self.logging.info("Attempt to start patient test: should be disabled")
        self.do_login(GENERAL_USER_PWD)
        touch_patient_test_log = self.touch_ui_object(self.po.home_screen.patient_test_button,
                                                      wait_for=PATIENT_DETAIL_SCREEN, timeout=5)
        assert not touch_patient_test_log, ASSERTION_ERROR + "Patient test button was unexpectedly enabled."

        self.log_complete()
