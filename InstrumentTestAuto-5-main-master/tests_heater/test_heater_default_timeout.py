from __future__ import absolute_import
import re

from framework.assay_general.base_test_general import BaseTestGeneral
from framework.test.base_constants import REGEXP_TIMESTAMP

REGEXP_TIMEOUT_START = REGEXP_TIMESTAMP + r'RSP:{TYPE:HTR, STATUS:OK_COMMAND_ACCEPTED, PAYLOAD:{}}'
REGEXP_TIMEOUT_END = REGEXP_TIMESTAMP + (r'EVENT:{SOURCE:INS,ID:12,NAME:XMSG_COMMAND_FAILED, '
                                         r'PAYLOAD:{SOURCE:HeaterMonitor,ERROR_CODE:ERROR_DXRUNNER_HTR_TIMEOUT}}')


class TestHeaterDefaultTimeout(BaseTestGeneral):

    def test_heater_default_timeout(self):
        self.log_start("Check that default heater timeout is 30s")

        self._open_the_door(wait_for_a_response=False)
        self._insert_a_strip("XMSG_STRIP_DETECTED")

        log = self.wait_for_serial_output("LOG: Heater Error: OnTickError, error=3607",
                                          wrapped_command="INS HTR 1 60",
                                          clear_timestamps=False,
                                          test_step=True,
                                          timeout=35)
        assert "ERROR_DXRUNNER_HTR_TIMEOUT" in log, "Expected heater timeout error but did not get it"
        # Read timestamps and check 30s
        match = re.search(REGEXP_TIMEOUT_START, log)
        start = self.console_datetime(match.group(1))
        match = re.search(REGEXP_TIMEOUT_END, log)
        end = self.console_datetime(match.group(1))
        assert 29 < (end - start).total_seconds() < 31, "Default heater timeout should have been 30 seconds"

        self.log_complete()
