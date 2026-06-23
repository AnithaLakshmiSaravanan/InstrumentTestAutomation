import itertools
import logging
import re

from parameterized import parameterized

from framework.application.application import enable_htr_debug_logging
from framework.assay_general.base_test_general import BaseTestGeneral
from framework.assay_general.constants import HEATER_MONITOR_COMMAND_COMPLETE, HEATER_COMMAND_ACCEPTED
from tests_heater.base_heater import BaseHeater
from tests_heater.test_heater import DEBUG_CONDITION, ERROR_CONDITION

# Each iteration is (heater setpoint, command timeout (ms), stability period (ms))
HEATER_SETTINGS = [
    (37, 0, ""),
    (38, 60000, 10000),
    (40, 1200000, 60000),
    (42, 30000, 4294967295),
]
# This must be higher than the longest command timeout:
SERIAL_WAIT_TIMEOUT_SECONDS = 300

class TestHeaterStability(BaseTestGeneral):

    def setup(self):
        self.serial_logger = logging.getLogger("framework.test.test")
        super(TestHeaterStability, self).setup()
        self.base_heater = BaseHeater()
        self.base_heater.HEATER_SET_LOG_LINE=re.compile(r'INS HTR\s1\s.*')
        # Enable heater debugging so that we can check timestamps and temperature is stable.
        self.set_heater_debug(True)
        self.turn_heater_off()
        # Wait for heater to cool down
        self.sleep(10)

    def teardown(self):
        self.turn_heater_off()
        self.serial_logger.removeFilter(self.base_heater.serial_logger_handler)
        self.set_heater_debug(False)
        self.base_heater.serial_logger_handler.close()

    def set_heater_debug(self, on_not_off):
        self.wait_for_serial_output(DEBUG_CONDITION, test_step=False, error_condition=ERROR_CONDITION,
                                    wrapped_command=enable_htr_debug_logging(enable=on_not_off))

    def turn_heater_off(self):
        self.wait_for_serial_output(HEATER_COMMAND_ACCEPTED,
                                    wrapped_command="INS HTR 0")
        self.wait_for_serial_output(HEATER_MONITOR_COMMAND_COMPLETE)


    @parameterized.expand(HEATER_SETTINGS)
    def test_heater_stability(self, target_temperature, temp_timeout_ms, min_stability_ms):
        self.log_start("Check stability period argument to heater command args: {} {} {}".format(
            target_temperature, temp_timeout_ms, min_stability_ms))


        cmd = "INS HTR 1 {} {} {}".format(target_temperature, temp_timeout_ms, min_stability_ms)
        if not min_stability_ms:
            # Default if not specified is 5s
            period_to_be_stable = 5.0
        else:
            period_to_be_stable = min_stability_ms / 1000.0
        if min_stability_ms and min_stability_ms > temp_timeout_ms > 0:
            # When stability is more than timeout, these are valid arguments and heater will start but...
            # the command will timeout before the stability period is reached, so we expect a timeout message
            self.wait_for_serial_output("ERROR_DXRUNNER_HTR_TIMEOUT",
                                          wrapped_command=cmd,
                                          test_step=True,
                                          timeout=(temp_timeout_ms//1000)+5)
        else:
            log = self.wait_for_serial_output(HEATER_MONITOR_COMMAND_COMPLETE,
                                              error_condition="Heater Error",
                                              wrapped_command=cmd,
                                              clear_timestamps=False,
                                              test_step=True,
                                              timeout=SERIAL_WAIT_TIMEOUT_SECONDS)
            assert "ERROR_DXRUNNER_HTR_TIMEOUT" not in log, "Got heater timeout error but did not expect it"
            assert "LOG: HTR at stable temperature" in log, "Expected stable temperature to be reached"

            lines = list(itertools.chain(*[output.message.split("\n") for output in
                                           self.base_heater.serial_logger_handler.heater_debug_messages]))

            self.base_heater.check_temperatures(lines,
                                                period_to_be_stable=period_to_be_stable,
                                                expected_set_point=target_temperature)

        self.log_complete()
