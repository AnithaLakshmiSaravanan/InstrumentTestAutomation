from __future__ import absolute_import
import re

from framework.test.base_constants import TEST_START, TEST_COMPLETE
from framework.test.test import BaseTestCase

RE_AUDIT_STACK_EXCEED = r"INFO \| SYS MON: Stack usage exceeded.*\((\d+)\% Used\)"


class TestApiStackKill(BaseTestCase):

    def check_for_stack_percent_in_audit_log(self):
        found = False
        audit_log = self.read_auditlog_file(timeout=30)
        for logline in audit_log:
            match = re.search(RE_AUDIT_STACK_EXCEED, str(logline))
            if match:
                found = True
                assert int(match.group(1)) >= 70, "Stack audit log report was less than 70%"
        return found

    def test_api_stack_kill(self):
        """
        Test that the instrument shuts down when stack overflows
        @return: N/A
        """
        title = "Overload stack and check for watchdog restart"
        self.logging.info(TEST_START + title)

        # Check that we are filling up the stack
        self.wait_for_serial_output("SYS MON : Stack usage exceeded",
                                    wrapped_command="STACK_KILL",
                                    test_step=True, timeout=30
                                    )

        # Due to non-deterministic timing we may shut down with CRITICAL or restart.
        # To detect which, wait 20 secs and try restart
        self.sleep(20)
        self.restart_uut()

        self.logging.info("Restarted, now check audit log")
        self.sleep(5)
        # Check audit log to cover V5P2-SSYSREQ-15584
        assert self.check_for_stack_percent_in_audit_log(), "Could not find stack warning in audit log"

        self.logging.info(TEST_COMPLETE + title)
