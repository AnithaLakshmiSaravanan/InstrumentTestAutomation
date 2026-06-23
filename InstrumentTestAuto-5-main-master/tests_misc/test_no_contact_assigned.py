from __future__ import absolute_import
import re

from framework.assay_general.base_test_general import BaseTestGeneral
from framework.test.base_constants import OK_STATUS, TEST_STEP

OK_COMMAND_ACCEPTED = "OK_COMMAND_ACCEPTED"
REGEXP_ECHEM_LOG = r'PAYLOAD:{ECHEM CONTACT VOLTAGES: \[(.*)\]'

PIN_CONFIG = """
INS SOP 2 1 0
INS SOP 3 1 1
INS SOP 4 1 2
INS SPST 2 1 2.0 2.1
INS SPST 3 1 2.0 2.1
INS SPST 4 1 2.0 2.1
""".strip().splitlines()


class TestNoContactAssigned(BaseTestGeneral):

    @staticmethod
    def parse_log(log):
        match = re.search(REGEXP_ECHEM_LOG, log)
        if match:
            slist = str(match.group(1)).split(', ')
            return [float(x) for x in slist]

    def test_no_contact_assigned(self):
        self.log_start("No measurement when no contact assigned")

        self._open_the_door()
        self._insert_a_strip("XMSG_STRIP_DETECTED")

        self.logging.info(TEST_STEP + "Set up pin configuration")
        for config in PIN_CONFIG:
            self.wait_for_serial_output(OK_STATUS, wrapped_command=config, test_step=True)

        self.logging.info(TEST_STEP + "Piezo move for first two contacts")
        self.wait_for_serial_output(OK_COMMAND_ACCEPTED, wrapped_command='INS PV 2 0 55', test_step=True)
        log = self.wait_for_serial_output("XMSG_LOGGING_PRINT", wrapped_command='INS FLLOG 8')
        contact_voltages = self.parse_log(log)
        assert all(contact_voltages[:2]), "Expected first two voltages to be non-zero"
        assert not any(contact_voltages[2:]), "Expected remaining voltages to be zero"

        self.logging.info(TEST_STEP + "Piezo move for first five contacts")
        self.wait_for_serial_output(OK_COMMAND_ACCEPTED, wrapped_command='INS FMOV 1 1 0.01 20', test_step=True)
        log = self.wait_for_serial_output("XMSG_LOGGING_PRINT")
        contact_voltages = self.parse_log(log)
        assert all(contact_voltages[:5]), "Expected first five voltages to be non-zero"
        assert not any(contact_voltages[5:]), "Expected remaining voltages to be zero"

        self.disable_piezo_logging()
        self.log_complete()
