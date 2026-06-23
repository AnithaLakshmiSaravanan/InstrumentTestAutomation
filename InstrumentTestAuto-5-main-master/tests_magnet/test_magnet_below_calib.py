from __future__ import absolute_import
import re

from framework.test.base_constants import TEST_COMPLETE, TEST_START
from tests_magnet.base_test_magnet import BaseTestMagnet


ADC_ERROR_THRESHOLD = 30000
ADC_OUTSIDE_THRESHOLD = int(ADC_ERROR_THRESHOLD * 1.1)
ADC_INSIDE_THRESHOLD = int(ADC_ERROR_THRESHOLD * 0.9)


class TestMagentBelowCalib(BaseTestMagnet):

    def test_magnet_below_calibration(self):
        title = "Error when magnet below calibration"
        self.logging.info(TEST_START + title)

        # Enable all magent debug
        self.magnet_set_debug_level(63)

        original_engaged_position = self.magnet_get_engaged()

        self.magnet_set_engaged(original_engaged_position + ADC_OUTSIDE_THRESHOLD)
        self.magnet_home()
        resp = self.magnet_engage("ERROR_CODE:ERROR_MOTOR_BELOW_CALIBRATION")
        assert resp, "Did not get expected ERROR_MOTOR_BELOW_CALIBRATION error on magnet engage"
        adc_position = int(re.findall(r"LOG: MM-STEPS: StepCount: .*, ADC-Pos: (\d+)", resp)[-1])

        self.logging.info("Using ADC position: {}".format(adc_position))
        self.magnet_set_engaged(adc_position + ADC_INSIDE_THRESHOLD)

        # Manual test for V5P2-SSYSVRF-7898 checked for threshold of 500 for not changing EEPROM but many instruments
        # have a natural variation of run to run in the thousands so this is not deterministically achievable. Also,
        # the requirement here V5P2-SSYSREQ-18449 says only "During successful magnet engagement, the software shall
        # update stored calibration values with latest valid magnet engaged position" so no need to cover the 500
        # threshold for coverage.
        # So, we handle either scenario here and retry 5 times to ensure we get an update at least once.

        set_position = []
        for i in range(5):
            self.logging.info("Iteration {}".format(i))
            self.magnet_home()
            resp = self.magnet_engage()
            match = re.search(r"WARN: Engaged position set (\d+)", resp)
            if match:
                set_position.append(True)
                new_position = int(match.group(1))
                new_stored_position = self.magnet_get_engaged()
                assert new_position == new_stored_position, (
                    "Expected engaged calibration set during engage {} to match stored {}".format(new_position,
                                                                                                  new_stored_position))
            else:
                set_position.append(False)
                matches = re.search(r"LOG: MM Engaged at: (\d+), Calibrated: (\d+)", resp)
                diff = abs(int(matches.group(1)) - int(matches.group(2)))
                self.logging.info("Engaged position close, diff: {}".format(diff))
                assert diff <= 500, "No new engaged position, but difference is > 500: {}".format(diff)

        self.logging.info("Set new position: {}".format(set_position))
        assert any(set_position), "None of the retries managed to set the position"

        self.logging.info(TEST_COMPLETE + title)
