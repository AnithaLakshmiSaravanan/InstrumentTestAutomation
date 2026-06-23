from __future__ import absolute_import
from framework.test.base_constants import OK_STATUS
from framework.test.test import BaseTestCase


REGEXP_SETTINGS_APPLIED = r"\d\d? \d\d\:\d\d:\d\d \d\d\d\d \| INFO \| Instrument Settings ([\d]+) Applied."


class TestAL_Settings(BaseTestCase):

    def settings_add(self, *args):
        return self.wait_for_serial_output(OK_STATUS, wrapped_command=" ".join(["settings add"] + list(args)))

    def settings_load(self):
        return self.wait_for_serial_output(OK_STATUS, wrapped_command="settings load")

    def test_auditlog_settings(self):
        description = "Check audit log entry for settings applied"
        self.logging.info("*** Test Started: {}".format(description))

        for iteration in range(2):
            self.settings_add()
            self.settings_load()
            auditlog = self.read_auditlog_file()
            match = self.find_str_in_audit_log_list(REGEXP_SETTINGS_APPLIED, auditlog, use_regexp=True)
            assert match, "Did not find settings applied in audit log"
            settings_number = int(match.group(1))
            if iteration == 0:
                first_settings_number = settings_number
            else:
                assert settings_number == first_settings_number + 1

        self.logging.info("*** Test Complete: {}".format(description))
