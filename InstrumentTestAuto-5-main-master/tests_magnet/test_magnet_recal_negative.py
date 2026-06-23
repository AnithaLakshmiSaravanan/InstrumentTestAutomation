from __future__ import absolute_import
import re

from framework.test.base_constants import TEST_START, TEST_COMPLETE
from tests_magnet.base_test_magnet import BaseTestMagnet

RE_RECALIBRATED_NEW_VALUES = r'new Home Position is (\d+), new Engaged Position is (\d+)'


class TestMagnetRecalibrateNegative(BaseTestMagnet):

    def check_order(self, resp, strings):
        lines = resp.splitlines()  # Split the string into lines
        index = 0  # Start at the first string in `strings`

        for line in lines:
            if strings[index] in line:
                index += 1  # Move to the next string once the current one is found
                if index == len(strings):  # If all strings are found in order
                    return True

        return False  # If not all strings were found in the correct order

    def test_magnet_recalibration_when_negative(self):
        title = "Check magnet homes and recalibrates in self-test when stored values are negative"
        self.logging.info(TEST_START + title)

        new_home = -1
        new_engaged = -1

        # NB have to wipe engaged first, then home, due to rules
        self.magnet_set_engaged(new_engaged)
        self.magnet_set_home(new_home)

        resp = self.magnet_do_self_test()
        match = re.search(RE_RECALIBRATED_NEW_VALUES, resp)
        assert match, "Did not find calibration positions set in self test"
        new_home = int(match.group(1))
        new_engaged = int(match.group(2))
        assert self.magnet_get_home() == new_home, "Self test and getter do not agree on home position"
        assert self.magnet_get_engaged() == new_engaged, "Self test and getter do not agree on engaged position"

        # Engage and redo self test for calibration set scenario to cover V5P2-SSYSREQ-17423
        self.magnet_engage()
        resp = self.magnet_do_self_test()
        assert self.check_order(resp, ["RSP:{TYPE:MAG, STATUS:OK_COMMAND_ACCEPTED",
                                       "LOG: New position: MOVING_HOME",
                                       "LOG: New position: MOVING_AWAY",
                                       "LOG: MAG STATS"
                                       ]), "Did not home magnet before self test"
        match = re.search(RE_RECALIBRATED_NEW_VALUES, resp)
        assert not match, "Unexpectedly found new calibration positions set in self test"

        assert self.magnet_get_home() == new_home, "Home position was modified unexpectedly"
        # Engaged position get modified each time it is engaged, so will have changed unless within 500, so
        # no deterministic test possible here

        self.logging.info(TEST_COMPLETE + title)
