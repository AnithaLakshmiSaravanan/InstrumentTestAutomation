from __future__ import absolute_import
import re

import numpy

from framework.assay_general.base_test_general import BaseTestGeneral
from framework.test.base_constants import XMSG_COMMAND_COMPLETE, OK_STATUS, OK_COMMAND_ACCEPTED
from tests_heater.base_heater import HEATER_DEBUG_LOG_LINE

# Expected values as per V5P2-SSYSREQ-15546 and V5P2-SSYSREQ-15547
SETPOINT = 36
HEATER_TIMEOUT = 30
THRESHOLD = 1.0

STABLE_TEMP = r'LOG: HTR at stable temperature: self-test'
REGEXP_STABLE_TEMP = STABLE_TEMP + r' \(([0-9.]+) to ([0-9.]+) in (\d+) ms\)'
STARTUP_TEST_CHECKS = ["WARN: HEATER_SELF_TEST START",
                       "WARN: HEATER_SELF_TEST PASSED",
                       "WARN: Self-Tests results: OHCT 1, PIEZO 1, SPECTRO 1 , MAGNET 1, HEATER 1"]


class TestHtrSelfTestStable(BaseTestGeneral):
    startup_log = None

    @classmethod
    def setup_class(cls, **kwargs):
        cls.startup_log = super(TestHtrSelfTestStable, cls).setup_class(**kwargs)

    def test_htr_self_test_stable(self):
        self.log_start("Heater reaches stability during self-test")

        # Confirm logging of stable temp during boot self-test
        match = re.search(REGEXP_STABLE_TEMP, self.startup_log)
        assert match, "Did not get stable temprature log line"
        temp_reached = float(match.group(2))
        time_taken = int(match.group(3)) / 1000
        self.logging.info("Reached {} in {}s".format(temp_reached, time_taken))
        assert numpy.isclose(SETPOINT, temp_reached, atol=THRESHOLD), "Did not reach expected temp {}".format(SETPOINT)
        assert time_taken <= HEATER_TIMEOUT, "Did not reach setpoint within {} ({})".format(HEATER_TIMEOUT, time_taken)
        # Tests from 6665
        for check in STARTUP_TEST_CHECKS:
            self.logging.info("Startup:  check for {}".format(check))
            assert check in self.startup_log, "Did not see expected heater self test message"

        log = self.wait_for_serial_output(OK_STATUS, wrapped_command="INS HTR")
        # Check for V5P2-SSYSREQ-15549
        assert "Heater On  : 0" in log, "Heater should be off after power-on self-test"

        # Check stability more explicitly in an on-demand self-test. The self-test checks the heater enabled state and
        # the heater state machine's enabled state. One of these isn't defaulted to the proper state. Just sending
        # off, checks one and says it's already off, so doesn't update the other. So you have to turn it on,
        # to set them both to on, then off to set them both to off.
        self.wait_for_serial_output(OK_COMMAND_ACCEPTED, wrapped_command="INS HTR 1")
        # Ensure heater off at start
        self.wait_for_serial_output(XMSG_COMMAND_COMPLETE, wrapped_command="INS HTR 0")
        self.wait_for_serial_output(OK_STATUS, wrapped_command="INS HTRDBG 1")
        log = self.wait_for_serial_output(STABLE_TEMP, wrapped_command="INS HTRST", timeout=HEATER_TIMEOUT)

        temps = re.findall(HEATER_DEBUG_LOG_LINE, log)

        last_time = 0

        for values in reversed(temps):
            timer = float(values[0])
            # Use CPLD temp as per V5P2-SSYSREQ-17421
            temp = float(values[2])
            self.logging.info("DBG: time {} temp {}".format(timer, temp))
            if not last_time:
                last_time = timer
            if not numpy.isclose(temp, SETPOINT, atol=THRESHOLD):
                assert last_time - timer > 5, "Temperature stable for less than 5 seconds"
                break

        self.log_complete()
