from __future__ import absolute_import
from framework.test.base_constants import OK_STATUS, TEST_START, TEST_COMPLETE
from framework.test.test import BaseTestCase

CORRUPT_OHCT_ERROR = "ERROR: OHCT SELF TEST DATA CORRUPT. Error code: 2114 : ERROR_OHCT_SELF_TEST_CRC_FAIL"


class TestOhctCorrupted(BaseTestCase):
    def teardown(self):
        self.logging.info("Teardown: restore OHCT data")
        self.wait_for_serial_output(OK_STATUS, wrapped_command="DEV OHCT_SELFTEST_RESET")
        startup_log = self.restart_uut()
        assert CORRUPT_OHCT_ERROR not in startup_log, "Teardown: Expected no OHCT error during startup"

    def test_ohct_corrupted(self):
        TEST_DESCRIPTION = "OHCT data corruption detection"
        self.logging.info(TEST_START + TEST_DESCRIPTION)

        self.wait_for_serial_output(OK_STATUS, wrapped_command="DEV OHCT_STABILITY", test_step=True)
        self.wait_for_serial_output(OK_STATUS, wrapped_command="DEV OHCT_SELFTEST_CORRUPT", test_step=True)
        self.wait_for_serial_output("ERROR_OHCT_SELF_TEST_CRC_FAIL",
                                    wrapped_command="DEV OHCT_STABILITY",
                                    test_step=True)
        startup_log = self.restart_uut()
        assert CORRUPT_OHCT_ERROR in startup_log, "Expected error 115-2114 during startup"
        assert "ERROR: OHCT EEPROM SELF TEST: CRC Failed" in startup_log, "Expected OHCT CRC failure in startup log"
        audit_log = self.read_auditlog_file()
        assert self.find_str_in_audit_log_list("ERROR_OHCT_SELF_TEST_CRC_FAIL | OHCT SELF TEST DATA CORRUPT",
                                               audit_log), \
            "Expected to find CRC fail in audit log"

        self.logging.info(TEST_COMPLETE + TEST_DESCRIPTION)
