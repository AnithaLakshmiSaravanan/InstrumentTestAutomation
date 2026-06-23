from __future__ import absolute_import
import re

import numpy

from framework.assay_general.base_test_general import BaseTestGeneral
from framework.test.base_constants import TEST_START, TEST_COMPLETE, REGEXP_TIMESTAMP


DELAY_MULTIPLIER = 1000
LEEWAY = 1

EXPECTED_DELAYS = [10, 3.5, 180, 1]
DELAY_SCRIPT = ["DELAY {}".format(int(DELAY_MULTIPLIER * x)) for x in EXPECTED_DELAYS]
# Cover the default argument with no arg (1000 ms)
DELAY_SCRIPT[-1] = "DELAY"

REGEXP_DELAY_START_TIME = REGEXP_TIMESTAMP + r"SCR---"
REGEXP_DELAY_END_TIME = REGEXP_TIMESTAMP + r"EVENT:{SOURCE:INS,ID:11,NAME:XMSG_COMMAND_COMPLETE"


class TestApiDelay(BaseTestGeneral):

    def test_delay(self):
        test_purpose = "Test the DELAY command"
        self.logging.info(TEST_START + test_purpose)

        output = self.execute_script_using_buff_upload(cmd_list=DELAY_SCRIPT,
                                                       clear_timestamps=False,
                                                       script_run_timeout=sum(EXPECTED_DELAYS)+10)
        starts = re.findall(REGEXP_DELAY_START_TIME, output)
        ends = re.findall(REGEXP_DELAY_END_TIME, output)
        starts = [self.console_datetime(x) for x in starts]
        ends = [self.console_datetime(x) for x in ends]
        assert len(starts) == len(ends), "Did not get matching number of DELAY start and end log lines"
        assert len(starts) == len(EXPECTED_DELAYS), "Did not get expected number of DELAY log lines"
        for i in range(len(starts)):
            delta = (ends[i] - starts[i]).total_seconds()
            assert numpy.isclose(delta, EXPECTED_DELAYS[i], atol=0.1), (
                "Expected actual delay {} and expected {} to match".format(delta, EXPECTED_DELAYS[i]))
            if i + 1 < len(starts):
                assert (starts[i + 1] - ends[i]).total_seconds() < 0.1, \
                    "Expected next delay to start when previous one finishes"

        self.logging.info(TEST_COMPLETE + test_purpose)
