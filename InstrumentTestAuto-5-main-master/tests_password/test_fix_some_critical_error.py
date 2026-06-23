"""
 During development some eeprom secondary cal getting corrupted. This should fix it.
 Errors were:
 CRITICAL: Error reading from extensible EEPROM: SHA2-256 check fail
 CRITICAL: MCU Authentication fail
 NB this is not a Jama test, do not add it to campaign.csv
"""
from __future__ import absolute_import
from framework.test.base_constants import OK_STATUS
from framework.test.test import BaseTestCase


class TestFixSecondaryCal(BaseTestCase):
    def test_fix_secondary_cal(self):
        self.wait_for_serial_output(OK_STATUS,
                                    wrapped_command="INS SECONDARY_CAL_RESET_DEFAULT",
                                    test_step=True)
