from __future__ import absolute_import
import numpy as np

from framework.assay_general.base_test_general import BaseTestGeneral
from framework.test.base_constants import TEST_START, TEST_COMPLETE, MAX_AUDITLOG_LINES



class TestAL_Purge(BaseTestGeneral):

    def test_auditlog_restart(self):
        description = "Check audit log for restart purge"
        self.logging.info(TEST_START + description)

        self.logging.info("Add {} fake lines to audit log".format(MAX_AUDITLOG_LINES))
        self.add_audit_log_lines(MAX_AUDITLOG_LINES)

        # Generate an actual auditlog entry
        self.do_login_admin()

        self.logging.info("Before restart, {} lines in log".format(self.get_audit_log_count()))

        # Restart
        restart_log = self.restart_uut()

        newlen = self.get_audit_log_count()
        self.logging.info("After restart, {} lines in log".format(newlen))
        assert newlen < (MAX_AUDITLOG_LINES + 50), "More lines than expected in audit log after restart with purge"

        self.logging.info(TEST_COMPLETE + description)

    def test_auditlog_purge_performance(self):

        description = "Check audit log for purge performance with large logs"
        self.logging.info(TEST_START + description)
        REPEATS = 20
        LINES_TO_ADD = 500
        MAX_TIME_ALLOWED = 5.0

        self.logging.info("Add {} fake lines to audit log".format(MAX_AUDITLOG_LINES))
        self.add_audit_log_lines(MAX_AUDITLOG_LINES)

        timings = []
        for rep in range(REPEATS):
            self.add_audit_log_lines(LINES_TO_ADD)

            count = self.get_audit_log_count()
            duration = self.purge_audit_log_lines()
            new_count = self.get_audit_log_count()

            self.logging.info("Purged {} lines in {}s".format(count - new_count, duration))
            timings.append(duration)
            assert duration < MAX_TIME_ALLOWED, "Purge took longer than allowed {}s".format(MAX_TIME_ALLOWED)

        self.logging.info("Max {}s Min {}s Average {}s".format(max(timings), min(timings), np.mean(timings)))

        self.logging.info(TEST_COMPLETE + description)
