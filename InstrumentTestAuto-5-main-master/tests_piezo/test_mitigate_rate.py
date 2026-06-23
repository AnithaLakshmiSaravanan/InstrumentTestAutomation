from __future__ import absolute_import
import re

from framework.assay_general.base_test_general import BaseTestGeneral
from framework.test.base_constants import XMSG_COMMAND_COMPLETE

REGEXP_PIEZO_VOLTAGE_LOG = r'\[(.*)\]LOG: PIEZO DRIVER (\d) = ([0-9.]+)'


class TestMitigateRate(BaseTestGeneral):

    def calculate_rates(self, log):
        self.logging.info("Piezo log: {}".format(log))
        voltages = {1: [], 2: [], 3: [], 4: []}
        matches = re.findall(REGEXP_PIEZO_VOLTAGE_LOG, log)
        assert matches, "Did not get any piezo logs"
        for match in matches:
            piezo = int(match[1])
            voltage = float(match[2])
            timestamp = self.console_datetime(match[0])
            voltages[piezo].append((timestamp, voltage))

        for piezo, vlist in voltages.items():
            # Check we have at least 2 intermediate values between 30V and 60V on each piezo
            assert len(vlist) >= 2, "Must be at least 2 intermediate voltages, got {}".format(vlist)
            voltage_diff = vlist[-1][1] - vlist[0][1]
            time_diff = vlist[-1][0] - vlist[0][0]
            abs_rate = abs(voltage_diff) / time_diff.total_seconds()
            self.logging.info(
                "Piezo {} Vdiff {} tdiff {} Rate {}".format(piezo, voltage_diff, time_diff.total_seconds(), abs_rate))
            assert abs_rate <= 60.0, "Piezo {} change rate must be < 60V/s. got {}".format(piezo, abs_rate)

    def test_mitigate_rate(self):
        self.log_start("Piezo voltage rate change is kept within spec (60V/s) for door open/close")

        self.enable_piezo_logging()

        self._open_the_door(wait_for_a_response=False)
        log = self.wait_for_serial_output("XMSG_FMOVE_CMPLT",
                                          test_step=True, clear_timestamps=False)
        self.calculate_rates(log)

        self.wait_for_serial_output(XMSG_COMMAND_COMPLETE, wrapped_command="INS DELAY 1000")

        self._close_the_door(wait_for_a_response=False)
        log = self.wait_for_serial_output("PIEZO DRIVER 4 = 29.99",
                                          test_step=True, clear_timestamps=False)
        self.calculate_rates(log)
        self.disable_piezo_logging()

        self.log_complete()
