from __future__ import absolute_import
import datetime
import re

from framework.assay_general.base_test_general import BaseTestGeneral
from framework.test.base_constants import TEST_START, TEST_STEP, TEST_COMPLETE, REGEXP_TIMESTAMP

DELAY_REL_ARG = 1000
LEEWAY = 1

DELAY_REL_UNDER_SCRIPT = (
    "MSG MSG1",
    "DELAY_REL_START",
    "DELAY {}".format(int(DELAY_REL_ARG * 0.5)),
    "DELAY_REL {}".format(DELAY_REL_ARG),
    "MSG MSG2",
)

DELAY_REL_OVER_SCRIPT = (
    "MSG MSG1",
    "DELAY_REL_START",
    "DELAY {}".format(int(DELAY_REL_ARG * 1.5)),
    "DELAY_REL {}".format(DELAY_REL_ARG),
    "MSG MSG2",
)

RE_MSG_TIME = r"\*\*\*\s+MSG\d" + REGEXP_TIMESTAMP + r"\s+\*\*\*"


class TestApiDelayRel(BaseTestGeneral):

    def test_delay_rel(self):
        test_purpose = "Test the DELAY_REL command"
        self.logging.info(TEST_START + test_purpose)

        expected_delay_max = datetime.timedelta(milliseconds=DELAY_REL_ARG + LEEWAY)
        expected_delay_min = datetime.timedelta(milliseconds=DELAY_REL_ARG - LEEWAY)

        self.logging.info(TEST_STEP + "Check delay_rel when timeout has not passed")

        output = self.execute_script_using_buff_upload(cmd_list=DELAY_REL_UNDER_SCRIPT)
        times = re.findall(RE_MSG_TIME, output)
        times = [self.console_datetime(x) for x in times]
        timediff = times[1] - times[0]
        self.logging.info("Timediff: {}".format(timediff.total_seconds()))
        assert expected_delay_min < timediff < expected_delay_max, (
            "Expected time diff to be approx {}ms".format(DELAY_REL_ARG))

        self.logging.info(TEST_STEP + "Check delay_rel when timeout has passed")

        output = self.execute_script_using_buff_upload(cmd_list=DELAY_REL_OVER_SCRIPT)
        times = re.findall(RE_MSG_TIME, output)
        times = [self.console_datetime(x) for x in times]
        timediff = times[1] - times[0]
        self.logging.info("Timediff: {}".format(timediff.total_seconds()))
        assert timediff > expected_delay_max, "Intermediate delay was longer than delay rel, so expect higher time diff"
        # DELAY_REL does take some time even if timeout is passed, so just check that it doesn't just do the delay anyway
        assert timediff < datetime.timedelta(milliseconds=DELAY_REL_ARG * 2), "Time diff should not be not doubled"

        self.logging.info(TEST_COMPLETE + test_purpose)
