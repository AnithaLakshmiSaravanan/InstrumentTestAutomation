"""
Testing the Heater Standby command

"""

from __future__ import absolute_import
import re

from parameterized import parameterized

from framework.application.application import enable_htr_debug_logging, ramp_instrument_temperature
from framework.assay_general.base_test_general import BaseTestGeneral
from framework.config.system import CONFIG

# Regular expression for the debug log line format.
from framework.immuno.base_test_immuno import ERROR_IMMUNO_PROCESSING
from framework.util.datacheck import in_tolerance

LOT_FILE = "dry_lcfs/standby_at_end.bin"

# Regular expressions to parse logs
DEBUG_LOG_LINE_RE_MCU_TEMP = r"HTRDBG: .* T\(MCU\)= (?P<mcu_temperature>[0-9.]+).* PWM = (?P<pwm>[0-9.]+)"
DEBUG_LOG_LINE_RE_MCU_MEANTEMP = r"HTRDBG: .* meanT\(MCU\)= (?P<mcu_temperature>[0-9.]+)"

# String to observe in logs to indicate a stable condition has been reached.
# See S-RD-DOUT-00224 Embedded Application APIs.docx"
STABLE_CONDITION = CONFIG.get('INSTRUMENT_MESSAGES', 'HEATER_STABLE_MESSAGE')
# String to observe in logs to indicate a debug condition has been reached.
# See S-RD-DOUT-00224 Embedded Application APIs.docx"
DEBUG_CONDITION = "HTRDBG"
# String to observe in logs to indicate an error condition has been reached.
# See S-RD-DOUT-00224 Embedded Application APIs.docx"
ERROR_CONDITION = "ERROR_"
# String for HTR_STANDBY accepted
STANDBY_ACCEPTED = "RSP:{TYPE:HTR_STANDBY, STATUS:OK_STATUS"
# Error when temp dips below HTR_STANDBY parameter
MIN_TEMP_ERROR = "ERROR_HEATER_BELOW_MINIMUM"

PARAMS_STANDBY_MIN_TEMPS_TRIGGERED = [
    # preset temperature, minTemp argument, error threshold
    # None for minTemp uses default value which is 35
    (37, None, 35),
    (34, 32, 32),
    (50, 45, 45),
]


class TestHeaterStandby(BaseTestGeneral):
    """Tests of the heater standby POC-18273
    """


    def teardown(self):
        self.set_htr_debug_mode(False)

    @staticmethod
    def htr_standby_command(minTemp=None):
        if minTemp:
            return "INS HTR_STANDBY {}".format(minTemp)
        else:
            return "INS HTR_STANDBY"

    @staticmethod
    def htr_command(setpoint=None, htr_timeout=None):
        if setpoint:
            cmd = "INS HTR 1 {}".format(setpoint)
            if htr_timeout:
                cmd += " {}".format(htr_timeout)
            return cmd
        else:
            return "INS HTR 0"

    def execute_htr_standby(self, minTemp=None, expect=STANDBY_ACCEPTED):
        return self.wait_for_serial_output(wait_for_value=expect,
                                           wrapped_command=self.htr_standby_command(minTemp),
                                           timeout=360,
                                           )

    def execute_htr(self, setpoint=None, htr_timeout=None):
        return self.wait_for_serial_output(wait_for_value="RSP:{TYPE:HTR, STATUS:OK_COMMAND_ACCEPTED",
                                           wrapped_command=self.htr_command(setpoint, htr_timeout))

    def execute_htr_ramp(self, setpoint, ramp_time):
        cmd = ramp_instrument_temperature(temperature=setpoint,
                                          timeout=ramp_time*1000)
        return self.wait_for_serial_output(wait_for_value=STABLE_CONDITION,
                                           wrapped_command=cmd,
                                           timeout=ramp_time + 10,
                                           )

    def set_htr_debug_mode(self, enable):
        return self.wait_for_serial_output(wait_for_value="HTRDBG",
                                           wrapped_command=enable_htr_debug_logging(enable))

    def wait_for_temperature_reached(self, timeout=30):
        return self.wait_for_serial_output(wait_for_value=STABLE_CONDITION,
                                           timeout=timeout)

    def preheat(self, setpoint):
        # Need to briefly set a heater before going into standby
        self.execute_htr(60)
        self.execute_htr_standby(1)
        self.execute_htr(setpoint, htr_timeout=60000)
        self.wait_for_temperature_reached(timeout=120)

    @parameterized.expand(PARAMS_STANDBY_MIN_TEMPS_TRIGGERED)
    def test_standby_min_temp(self, preset, minTemp, errtemp):
        """
         Confirm the min temp check with htr_standby
         DONE Check HTR_STANDBY followed by HTR
         DONE Check heat up to a high temp then heater standby with arg set to temp just slightly lower (to check error occurs) (R1)
         DONE Heat to 36 then standby with no args and let cool till error (R1)
         DONE Heat to 34 then standby with arg 32 and let cool till error (R1)
         DONE Check PWM goes off when in standby and that temp goes down within a few seconds (R2)
        """
        test_id = "HTR_STANDBY minTemp set to {!s}, preheated to {!s} should trigger error below {!s}".format(preset, minTemp, errtemp)
        self.logging.info("TEST STARTED: {}".format(test_id))

        # Set preheated temp
        self.logging.info("Try to reach preset temp")
        self.set_htr_debug_mode(True)
        self.preheat(preset)
        self.logging.info("Reached preset temp")

        # Put into standby with arg, wait for error
        expected_error = MIN_TEMP_ERROR
        log = self.execute_htr_standby(minTemp, expected_error)
        self.set_htr_debug_mode(False)

        # Parse log
        temps = re.findall(DEBUG_LOG_LINE_RE_MCU_MEANTEMP, log)
        last_temp = float(temps[-1])

        self.logging.info("Last mean temp before error = {}, expected {}".format(last_temp, errtemp))
        assert in_tolerance(last_temp, errtemp, 0.5), "Last temperature not close to expected error point"

        temps = re.findall(DEBUG_LOG_LINE_RE_MCU_TEMP, log)
        initial_temp = float(temps[0][0])
        # Samples every 100ms, so sample 20 is after 2.0s
        sample_no = 20
        after_a_bit = float(temps[sample_no][0])
        self.logging.info("Temp and PWM immediately after standby {!s} and after {!s} samples: {!s}".format(temps[0], sample_no, temps[sample_no]))
        assert after_a_bit < initial_temp, "Temperature not reducing a short period after standby"
        assert str(temps[0][1]) == "100" and str(temps[sample_no][1]) == "100", "PWM is not off"

        self.logging.info("TEST COMPLETED: {}".format(test_id))

    def test_standby_up_and_down(self):
        """
         Confirm that standby can be followed by higher or lower temp without error
         DONE Check standby followed by HTR with both high and low temperatures
        """
        test_id = "HTR_STANDBY followed by HTR up and down"
        self.logging.info("TEST STARTED: {}".format(test_id))

        preset = 36
        # Set preheated temp
        self.logging.info("Try to reach preset temp")
        self.set_htr_debug_mode(True)
        self.preheat(preset)
        self.logging.info("Reached preset temp")

        temp_pattern = [46, 36, 46, 36]
        for temp in temp_pattern:
            self.logging.info("Now go to temperature {}".format(temp))
            self.execute_htr_standby()
            self.execute_htr(temp)
            self.wait_for_temperature_reached()

        self.set_htr_debug_mode(False)

        self.logging.info("TEST COMPLETED: {}".format(test_id))

    def test_standby_then_ramp(self):
        """
            Confimr HTR_RAMP can follow standby without error
                DONE Check HTR_STANDBY followed by HTR_RAMP
        """
        test_id = "HTR_STANDBY followed by HTR_RAMP"
        self.logging.info("TEST STARTED: {}".format(test_id))

        preset = 36
        # Set preheated temp
        self.logging.info("Try to reach preset temp")
        self.set_htr_debug_mode(True)
        self.preheat(preset)
        self.logging.info("Reached preset temp")

        self.logging.info("Now go to standby")
        self.execute_htr_standby()
        self.sleep(20)
        self.logging.info("Now ramp")
        self.execute_htr_ramp(44, 100)
        self.set_htr_debug_mode(False)

        self.logging.info("TEST COMPLETED: {}".format(test_id))

    def test_standby_at_end_of_lcf(self):
        """
            DONE Have heater standby at end of LCF and see if it triggers an error after test finished
                 and check if can start a new test (and that test successfully heats) (R3, R4)
        """
        test_id = "HTR_STANDBY 30 at end of LCF doesn't give error after test"
        self.logging.info("TEST STARTED: {}".format(test_id))

        self.logging.info("Run first run of test")
        self.execute_dry_lcf(error_condition=ERROR_IMMUNO_PROCESSING,
                             lot_file=LOT_FILE,
                             assay="ddimer",
                             sample_type="PLASMA",
                             script_timeout=150)
        # We don't want to see an error after the LCF completed so wait for a bit to check
        self.logging.info("Confirm no error after test")
        expect_timeout = self.wait_for_serial_output(wait_for_value=MIN_TEMP_ERROR,
                                                     test_step=False,
                                                     timeout=120)
        assert expect_timeout is False, "Unexpected min temp error occurred"

        # Run it again
        self.logging.info("Run second run of test")
        # Wake up screen just in case
        self.wait_for_serial_output(wait_for_value="OK_STATUS",
                                    wrapped_command="GUI TOUCH 1 1")
        self.execute_dry_lcf(error_condition=ERROR_IMMUNO_PROCESSING,
                             lot_file=LOT_FILE,
                             assay="ddimer",
                             sample_type="PLASMA",
                             script_timeout=150,
                             scan_lot_file=False,
                             log_in=False
                             )

        self.logging.info("TEST COMPLETED: {}".format(test_id))
