from __future__ import absolute_import
from framework.test.test import BaseTestCase

class TestAL_Power(BaseTestCase):

    def test_auditlog_power(self):
        description = "Check audit log entry for power cycles"
        self.logging.info("*** Test Started: {}".format(description))

        auditlog = self.read_auditlog_file()
        assert self.find_str_in_audit_log_list("INFO | Unit powered up and initialised.", auditlog)

        self.restart_uut()

        auditlog = self.read_auditlog_file()
        assert self.find_str_in_audit_log_list("INFO | Unit powering off! Powered off by USER.", auditlog)

        self.logging.info("*** Test Complete: {}".format(description))
