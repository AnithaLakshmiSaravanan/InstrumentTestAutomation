from framework.assay_general.base_test_general import BaseTestGeneral
from framework.eeprom.eeprom import EEPROM
from tests_file_system.operator import Operator

FACTORY_FRESH_VALUE = 0xFAC7FE54
BOOTED_VALUE = 0xb007ed
FACTORY_FLAG_ID = 'Factory Fresh Indicator Flag'

class TestFactoryFresh(BaseTestGeneral):

    def setup(self):
        self.eeprom = EEPROM()

    def test_factory_fresh(self):
        self.log_start("Check factory fresh value")
        self.logging.info("Check for initial state of factory flag")
        factory_fresh_flag_initial = self.eeprom.direct_get(FACTORY_FLAG_ID)
        assert factory_fresh_flag_initial == BOOTED_VALUE, "Initial flag value should be BOOTED value"

        # We will create and delete an operator just to make sure that some of the Stickies have changed from default
        new_user = Operator()
        new_user.add_to_instrument(self)
        new_user.delete_from_instrument(self)

        initial_stickies = self.get_stickies()
        self.logging.info(f"Initial Stickies: {initial_stickies}")

        self.eeprom.direct_set(FACTORY_FLAG_ID, FACTORY_FRESH_VALUE)

        log = self.restart_uut()
        assert "LOG: 1st post-factory boot: initialising STICKIES" in log, \
            "Did not find post-factory log message on reboot"

        factory_fresh_flag = self.eeprom.direct_get(FACTORY_FLAG_ID)
        self.logging.info(f"Factory fresh flag: {factory_fresh_flag:x} ")
        assert factory_fresh_flag == BOOTED_VALUE, f"Expected factory fresh flag to be {BOOTED_VALUE:x}"

        stickies = self.get_stickies()
        self.logging.info(f"Final Stickies: {stickies}")

        assert stickies['stickyPatientSearchId'] == 1
        assert stickies['stickyTestSequenceNumber'] == 1
        assert stickies['stickyOperatorSequenceNumber'] == 0

        self.log_complete()
