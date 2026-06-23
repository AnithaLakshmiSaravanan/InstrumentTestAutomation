from __future__ import absolute_import
import re

from framework.assay_general.base_test_general import BaseTestGeneral
from framework.assay_general.constants import HEATER_MONITOR_COMMAND_COMPLETE
from framework.test.base_constants import REGEXP_TIMESTAMP

REGEXP_TIMEOUT_START = REGEXP_TIMESTAMP + r'RSP:{TYPE:HTR, STATUS:OK_COMMAND_ACCEPTED, PAYLOAD:{}}'
REGEXP_TIMEOUT_END = REGEXP_TIMESTAMP + r'.*' + HEATER_MONITOR_COMMAND_COMPLETE


class TestHeaterNoTimeout(BaseTestGeneral):

    def test_heater_no_timeout(self):
        self.log_start("Check that no heater timeout when timeout is passed in as 0")

        self._open_the_door(wait_for_a_response=False)
        self._insert_a_strip("XMSG_STRIP_DETECTED")

        log = self.wait_for_serial_output(HEATER_MONITOR_COMMAND_COMPLETE,
                                          error_condition="Heater Error",
                                          wrapped_command="INS HTR 1 60 0",
                                          clear_timestamps=False,
                                          test_step=True,
                                          timeout=300)
        assert "ERROR_DXRUNNER_HTR_TIMEOUT" not in log, "Got heater timeout error but did not expect it"
        assert "LOG: HTR at stable temperature" in log, "Expected stable temperature to be reached"
        # Read timestamps and check >30s
        match = re.search(REGEXP_TIMEOUT_START, log)
        start = self.console_datetime(match.group(1))
        match = re.search(REGEXP_TIMEOUT_END, log)
        end = self.console_datetime(match.group(1))
        assert (end - start).total_seconds() > 31, "Heating unexpectedly less than default 30 seconds timeout"

        self.log_complete()
