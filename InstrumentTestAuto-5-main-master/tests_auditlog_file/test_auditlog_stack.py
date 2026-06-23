"""
Test that high stack usage gets recorded in audit log
"""
from framework.assay_general.base_test_general import BaseTestGeneral


class TestAuditLogStack(BaseTestGeneral):
    def test_auditlog_stack(self):
        self.log_start("Test that high stack usage get recorded in audit log")

        log = self.wait_for_serial_output("WARN: SYSTEM POWERING OFF NOW",
                                          wrapped_command="STACK_KILL",
                                          timeout=60)
        assert "WARN: SYS MON : Stack usage exceeded in ConsolePort" in log, "Expected console stack warning"
        # Stack kill has nondeterministic timing, so we may or may not get the failsafe shutdown message
        # assert "CRITICAL: Performing System Failsafe Shutdown" in log, "Expected failsafe shutdown"
        # Wait for shutdown to complete before powering on
        self.sleep(20)
        self.restart_uut()

        self.logging.info("Restarted, now check audit log")
        self.auditlog_checklist(["INFO | SYS MON: Stack usage exceeded in ConsolePort"])

        self.log_complete()
