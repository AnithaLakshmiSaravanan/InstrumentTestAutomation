"""
Testing the Heater Temperature Setpoint Interface.

"""

from __future__ import absolute_import

import re

from parameterized import parameterized

from framework.application.application import enable_htr_debug_logging, ramp_instrument_temperature
from framework.config.system import CONFIG
from framework.immuno.immuno_constants import ERROR_BAD_ARGS
from framework.inr.base_test_inr import BaseTestInr
from framework.test.base_constants import TEST_STEP
from framework.util.datacheck import has_downward_trend

# <editor-fold desc="Globals">

# Line number of docstring that contains summary.
SUMMARY_LINE_NUM = 0

# Sensible default for temperature stabilisation timeout, in milliseconds.
DEFAULT_TIMEOUT_MS = 30000
# Sensible default for calibration k1 NTC constant.
DEFAULT_K1 = 102.4
# Sensible default for calibration k2 NTC constant.
DEFAULT_K2 = 99.3
# Sensible default for calibration k3 NTC constant.
DEFAULT_K3 = 0.
# Sensible default for calibration offset.
DEFAULT_OFFSET = 2.
# Sensible default for calibration slope.
DEFAULT_SLOPE = 1.
# Sensible default for time the heater must be stable at before publishing complete, in milliseconds.
DEFAULT_TIME_TEMP_REQ_STABLE = 1000

# Sensible default for temperature for use between tests, in degrees C.
DEFAULT_TEMPERATURE = 30.

# Serial debug port timeout, in seconds.
SERIAL_TIMEOUT_SEC = 60

# Time to wait for cool down during teardown, in seconds.
COOLDOWN_TIME_SEC = 5

# Regular expression for the debug log line format.
DEBUG_LOG_LINE_RE_SETPOINT = re.compile(r"HTRDBG: .* Tset = (?P<setpoint_temperature>[0-9.]+)")
DEBUG_LOG_LINE_RE_MCU_TEMP = r"HTRDBG: .* T\(MCU\)= (?P<mcu_temperature>[0-9.]+)"
DEBUG_LOG_LINE_RE = re.compile(r"HTRDBG: .* Tset = (?P<setpoint_temperature>\d+)")
DEBUG_LOG_LINE_RE_MCU_TEMP_TIMESTAMPED = r"\[(?P<timestamp>[0-9:.\-T]+)\]HTRDBG: .* T\(MCU\)= (?P<mcu_temperature>[0-9.]+)"

# String to observe in logs to indicate a stable condition has been reached. See section 5.9 of "8256 0596 WIP22
# Embedded Application APIs.docx"
STABLE_CONDITION = CONFIG.get('INSTRUMENT_MESSAGES', 'HEATER_STABLE_MESSAGE')
# String to observe in logs to indicate a debug condition has been reached. See section 5.9 of "8256 0596 WIP22
# Embedded Application APIs.docx"
DEBUG_CONDITION = "HTRDBG"
# String to observe in logs to indicate an error condition has been reached. See section 5.9 of "8256 0596 WIP22
# Embedded Application APIs.docx"
ERROR_CONDITION = "ERROR_"


# temperature_set_point, timeout
SET_POINT_RETAINED = [(39., 2.),
                      (43., 120.),]


# setpoint_temperature, expected_temperature, slope, offset, timeout
SET_POINT = [(37., 37., 1., 0., 30.),
             (50., 50., 1., 0., 30.),
             (60., 60, 1., 0., 90.)]

# temperature_setpoint, expected_temperature, time_out
TEMP_TIME_OUT = [(37., 37., 0.8),
                 (42., 42., 0.8)]

# temperature_setpoint, time_out
RAMP_SETPOINTS = [
    (50.1, 40.),
    (60.1, 120.)]


class TestHeater(BaseTestInr):
    """Tests of the heater.

    POC-4255
    """

    @staticmethod
    def set_heater_temperature(requested_temp_setpoint, heater_enable=True, use_default=False,
                               timeout_ms=DEFAULT_TIMEOUT_MS, k1=DEFAULT_K1, k2=DEFAULT_K2, k3=DEFAULT_K3,
                               offset=DEFAULT_OFFSET, slope=DEFAULT_SLOPE, time_temp_req_stable=DEFAULT_TIME_TEMP_REQ_STABLE):
        """Construct serial command for enabling/disabling heater, setting temperature setpoint and calibration.

            See section 5.9 of "8256 0596 WIP22 Embedded Application APIs.docx"

            :param Optional float requested_temp_setpoint: Requested temperature setpoint, in degrees C, or None for default only
            :param boolean heater_enable: Set True to enable the heater
            :param boolean use_default: Set True to assume default parameters will be used rather than new ones sent
            :param int timeout_ms: Timeout, in milliseconds in case temperature fails to stabilise at setpoint
            :param float k1: NTC k1 constant
            :param float k2: NTC k1 constant
            :param float k3: NTC k1 constant
            :param float offset: Linear calibration curve offset
            :param float slope: Linear calibration curve slope
            :param float time_temp_req_stable: duration of stability required
            :return function that returns the serial command
        """
        cmd = "HTR"
        if use_default or requested_temp_setpoint is None:
            if requested_temp_setpoint is None:
                command = 'INS {} {}'.format(cmd, 1 if heater_enable else 0)
            else:
                command = 'INS {} {} {}'.format(cmd, 1 if heater_enable else 0, requested_temp_setpoint)
        else:
            command = 'INS {} {} {} {} {} {} {} {} {} {}'.format(cmd, 1 if heater_enable else 0, requested_temp_setpoint,
                                                                 timeout_ms, time_temp_req_stable,  k1, k2, k3, offset, slope)
        return command

    @staticmethod
    def check_correct_temperature_setpoint(expected_setpoint, debug_log):
        """Check, by looking at the debug log output, that the correct temperature setpoint has been set.

            :param float expected_setpoint: Expected temperature setpoint, in degrees C
            :param string debug_log: Captured raw debug log
            :return boolean : True if correct temperature setpoint is present in debug log output
            :return string : The actual temperature setpoint found in debug log output
        """
        correct_setpoint_present = False
        actual_setpoint_temperature = "No setpoint present"

        log_lines = debug_log.splitlines()

        for line in log_lines:
            matched_parts = re.match(DEBUG_LOG_LINE_RE, line)
            if matched_parts:
                # Always report the most recently found actual setpoint.
                actual_setpoint_temperature = matched_parts.group('setpoint_temperature')

                if float(expected_setpoint) == float(str(actual_setpoint_temperature)):
                    correct_setpoint_present = True
                    break

        return correct_setpoint_present, actual_setpoint_temperature

    def set_temperature_check_response(self, temperature_setpoint, expected_setpoint, offset=DEFAULT_OFFSET,
                                       slope=DEFAULT_SLOPE, timeout=SERIAL_TIMEOUT_SEC, expect_timeout=False,
                                       wait_for_stable=True, use_default=False, heater_enable=True, cmd_timeout=DEFAULT_TIMEOUT_MS):
        """Send heater temperature set command to the device and extract the response string from the serial output.

            :param Optional float temperature_setpoint: Requested temperature setpoint, in degrees C, or None for default only
            :param Optional float expected_setpoint: Expected temperature setpoint, in degrees C, or None if checking for invalid
            :param float offset: Linear calibration curve offset
            :param float slope: Linear calibration curve slope
            :param float timeout: Timeout to allow for waiting for temperature stabilization is expected
            :param boolean expect_timeout: Set True if a timeout waiting for temperature stabilization is expected
            :param boolean wait_for_stable: Set False to ignore timeout waiting for temperature stabilization
            :param boolean use_default: Set True to assume default parameters will be used rather than new ones sent
            :param boolean heater_enable: Set True to enable the heater
            :param int cmd_timeout: time in ms for command to timeout
        """

        if not wait_for_stable and expected_setpoint is None:
            expected_condition = "ERROR_HEATER_INVALID_SETPOINT"
            self.logging.info("***TEST Step Setpoint: Expecting ERROR_HEATER_INVALID_SETPOINT")
        else:
            expected_condition = STABLE_CONDITION
            self.logging.info("***TEST Step Setpoint: Expecting Stable message")

        def do_wait_for_serial_output():
            """ A convenience to streamline the calls to wait_for_serial_output().

            :return: Console output
            """
            return self.wait_for_serial_output(
                expected_condition,
                timeout=timeout,
                test_step=False,
                error_condition=ERROR_CONDITION,
                wrapped_command=self.set_heater_temperature(temperature_setpoint, offset=offset, slope=slope,
                                                            use_default=use_default, heater_enable=heater_enable,
                                                            timeout_ms=cmd_timeout))

        console_output = ""
        if expect_timeout:
            timed_out = False

            self.logging.info("***TEST Step : Expecting a timeout, run command")

            console_output = do_wait_for_serial_output()
            # TimeoutError is manifested as a False response, because test_step is False
            if not console_output:
                timed_out = True
                self.logging.info("***TEST Step Setpoint: timed out as expected")

            if not timed_out:
                raise AssertionError("Expected to timeout but didn't.")

            # Return without checking the actual temperatures reported.
            return
        else:
            try:
                console_output = do_wait_for_serial_output()
            # TimeoutError is manifested as an AssertionError.
            except AssertionError as e:
                # Only ignore this exception if we want to timeout before temperature has stabilised.
                if wait_for_stable:
                    raise e

        if wait_for_stable and expected_setpoint is not None:
            # Check console output to determine if the setpoint was reached.
            correct_setpoint_present, actual_setpoint_temperature = \
                self.check_correct_temperature_setpoint(expected_setpoint, console_output)
            assert correct_setpoint_present, "Expected setpoint not reached. Expected: {}, Actual: {}".format(
                expected_setpoint, actual_setpoint_temperature)

        return True

    def cooldown(self, time_in_s=30):
        """ Wait some time for the heater to cool down
                :param int time_in_s: time to wait (default 30s)
        """
        self.logging.info("***Heater Cooldown: Disable heater and wait {}s".format(time_in_s))
        self.set_heater_temperature(None, heater_enable=False)
        self.sleep(time_in_s)

    def setup(self):
        """ Setup heater debug logging.
        """
        super(TestHeater, self).setup()
        self.cooldown()

        self.wait_for_serial_output(
            DEBUG_CONDITION,
            test_step=False,
            error_condition=ERROR_CONDITION,
            wrapped_command=enable_htr_debug_logging())

    def teardown(self):
        """ Tear down after debug logging.

        Since these tests heat up the device should we allow some cooling time to reduce timing flakiness.

        We expect to see a response such as:

        RSP:{TYPE:HTRDBG, STATUS:OK_STATUS, PAYLOAD:{}}
        """
        try:
            self.wait_for_serial_output(
                STABLE_CONDITION,
                timeout=COOLDOWN_TIME_SEC,
                test_step=False,
                error_condition=ERROR_CONDITION,
                wrapped_command=self.set_heater_temperature(DEFAULT_TEMPERATURE,
                                                            use_default=True,
                                                            heater_enable=False))
        # TimeoutError is manifested as an AssertionError.
        except AssertionError:
            # We don't care if we time out in the case since this allows more time for cooling down.
            pass
        finally:
            self.sleep(COOLDOWN_TIME_SEC)

        self.wait_for_serial_output(
            DEBUG_CONDITION,
            test_step=False,
            error_condition=ERROR_CONDITION,
            wrapped_command=enable_htr_debug_logging(enable=False))

    @parameterized.expand(SET_POINT)
    def test_temperature_setpoint(self, setpoint_temperature, expected_temperature, slope, offset, timeout):
        """Check that the temperature reaches stability at setpoint across a range of calibration parameters.

        Set the temperature to 37, the slope to 1 and the intercept to 0. Ensure that the debug logging Tset is showing
         37 and that a stable event is reported within the timeout.
         Set the temperature to 50, the slope to 1 and the intercept to 0. Ensure that the debug logging Tset is showing
         55 and that a stable event is reported within the timeout.
         Set the temperature to 60, the slope to 1 and the intercept to 0. Ensure that the debug logging Tset is showing
         60 and that a stable event is reported within the timeout.
        """
        self.logging.info("***Test Start : setpoint check\n SP {} ET {} SLP {} OS {}".format(
                              setpoint_temperature, expected_temperature, slope, offset))

        self.cooldown(30)
        if setpoint_temperature < 40:
            self.cooldown(90)

        self.set_temperature_check_response(setpoint_temperature, expected_temperature, timeout=timeout, slope=slope,
                                            offset=offset, cmd_timeout=timeout*1000)

        self.logging.info("***Test Complete : setpoint check\n SP {} ET {} SLP {} OS {}".format(
                              setpoint_temperature, expected_temperature, slope, offset))

    @parameterized.expand(TEMP_TIME_OUT)
    def test_temperature_timeout(self, temperature_setpoint, expected_temperature, time_out):
        """Check that timeout occurs if set too short compared to the time it takes for temperature to stabilise.

        Set the temperature to say 37, set the timeout to 1 seconds - a timeout should be reported.

        Set the temperature to say 42, set the timeout to 1 seconds - a timeout should be reported.

        Warning: since this is a timing-based test it has the strong likelihood of being flaky.
        """

        self.logging.info("***Test Start : time out ")

        self.cooldown()
        if temperature_setpoint < 45:
            self.cooldown()

        self.set_temperature_check_response(temperature_setpoint=temperature_setpoint, expected_setpoint=expected_temperature,
                                            timeout=10, expect_timeout=True, cmd_timeout=time_out*1000)

        self.logging.info("***Test Complete : time out ")

    def test_invalid_setpoint(self):
        """ Check that an invalid setpoint error is raised.

        Set the temperature to 67.1, ensure that an invalid setpoint error is returned.
        Set the temperature to 29.5, ensure that an invalid setpoint error is returned.
        Set the temperature to 37, the slope to 1.5 and intercept to 0. Ensure that an invalid setpoint error is
         returned.
        Set the temperature to 42, the slope to 1 and the intercept to 9. Ensure that an invalid setpoint error is
         returned.
        """

        def check_invalid_setpoint(setpoint_temperature, slope, offset):

            self.logging.info("***Test Start : invalid: \n SP {} SLP {} OS {}".format(
                              setpoint_temperature, slope, offset))

            self.set_temperature_check_response(setpoint_temperature, None, slope=slope, offset=offset,
                                                wait_for_stable=False)

            self.logging.info("***Test Complete : invalid: \n SP {} SLP {} OS {}".format(
                              setpoint_temperature, slope, offset))

        params = [
            (check_invalid_setpoint, 67.1, DEFAULT_SLOPE, DEFAULT_OFFSET),
            (check_invalid_setpoint, 29.5, DEFAULT_SLOPE, DEFAULT_OFFSET),
            (check_invalid_setpoint, 37., 1.5, 0.),
            (check_invalid_setpoint, 42., 1., 9.)
        ]

        for p in params:
            yield p

    def test_change_setpoint_after_stable(self):
        """ Tests that a different temperature can be set after an initial setting.

        Set the temperature to 37, the slope to 1 and the intercept to 0, ensure that a stable event is reported, then
         set the temperature to 42, ensure that a stable event is reported and that the Tset is showing 42.
         Repeat for 52, 57, 60

        """

        self.logging.info("***Test Start : " + "change: ")
        self.cooldown()

        self.set_temperature_check_response(37., 37., slope=1., offset=0.)
        self.set_temperature_check_response(42., 42., slope=1., offset=0.)
        self.set_temperature_check_response(47., 47., slope=1., offset=0.)
        self.set_temperature_check_response(52., 52., slope=1., offset=0.)
        self.set_temperature_check_response(57., 57., slope=1., offset=0.)
        self.set_temperature_check_response(60., 60., slope=1., offset=0.)

        self.logging.info("***Test Complete : " + "change: ")

    def test_change_setpoint_before_stable(self):
        """ Tests that a different temperature can be set before the first setting has stabilised.

        Set the temperature to 37, the slope to 1 and the intercept to 0, before a stable event is output, set the
         temperature to 42, ensure that a stable event is reported and that Tset is showing 42.

         Repeat for 50/55

        Warning: since this is a timing-based test it has the strong likelihood of being flaky.
        """

        self.logging.info("***Test Start : " + "changebs: ")
        self.cooldown(45)

        self.set_temperature_check_response(37., 37., slope=1., offset=0., use_default=False, timeout=2,
                                            wait_for_stable=False)
        self.set_temperature_check_response(42., 42., use_default=True)

        self.set_temperature_check_response(50., 50., slope=1., offset=0., use_default=False, timeout=9,
                                            wait_for_stable=False)
        self.set_temperature_check_response(55., 55., use_default=True, cmd_timeout=250000, timeout=280)

        self.logging.info("***Test Complete : " + "changebs: ")

    @parameterized.expand(SET_POINT_RETAINED)
    def test_setpoint_is_retained(self, temperature_set_point, timeout):
        """ Check that the set point is retained even if the heater is turned off and on again.

        Set the temperature to 39, the slope to 1 and the intercept to 0, before a stable event is output, turn the
         heater off, using INS HTR 0, then turn the heater back on using INS HTR 1, ensure that a stable event is
         reported and that Tset is showing 39. This tests that the platform has "remembered" the previous setting.

        Warning: since this is a timing-based test it has the strong likelihood of being flaky.
        """

        self.logging.info("***Test Start : " + "retained: ")

        self.cooldown(60)

        self.set_temperature_check_response(temperature_set_point, None, slope=1., offset=0., timeout=timeout, wait_for_stable=False)
        self.logging.info("***Test Step: retaining setpoint, turn off heater")
        self.set_temperature_check_response(None, None, heater_enable=False, use_default=True, timeout=3,
                                            wait_for_stable=False)
        self.logging.info("***Test Step: retaining setpoint, turn on heater")
        self.set_temperature_check_response(None, temperature_set_point, use_default=True)

        self.logging.info("***Test Complete : " + "retained: ")

    def run_ramp_command(self, target_temperature, ramp_timeout_s, clear_timestamps=True):
        self.logging.info("***Test Step: Get HTR_RAMP command")
        ramp_htr_command = ramp_instrument_temperature(temperature=target_temperature,
                                                       timeout=ramp_timeout_s*1000)
        self.logging.info("***Test Step: Send HTR_RAMP command {}".format(ramp_htr_command))
        return self.wait_for_serial_output(STABLE_CONDITION,
                                           timeout=ramp_timeout_s + 10,
                                           wrapped_command=ramp_htr_command,
                                           clear_timestamps=clear_timestamps)

    def test_negative_ramp(self):
        """Test that we can passively cool the temperature using HTR_RAMP with a lower temperature than is current.

        """
        self.logging.info("***Test Start : Negative htr_ramp")

        self.cooldown()

        # Set initial temperature.
        self.set_temperature_check_response(39., 39., timeout=600)

        self.logging.info("***Test Step : Get HTR_RAMP command")

        # Send the HTR_RAMP command to set the temperature to 34 with a timeout of 1.5 minutes
        # (due to passive cooling it could take some time to decrease the temperature).

        htr_ramp_output = self. run_ramp_command(34, 90)

        self.logging.info("***Test Step : Check for downward trend")
        # Get the list of MCU Temperatures from the HTRDBG output, then verify the temperature is decreasing.
        mcu_temps = [float(x) for x in re.findall(DEBUG_LOG_LINE_RE_MCU_TEMP, htr_ramp_output)]
        self.logging.info("***Test Step : Check for downward trend from numbers {}".format(mcu_temps))
        downward_trend = has_downward_trend(mcu_temps, 0.5)
        assert downward_trend is True, "***TEST FAIL: Temperature did not decrease."

        self.logging.info("***Test Complete : Negative htr_ramp")

    @parameterized.expand(RAMP_SETPOINTS)
    def test_ramp_setpoints(self, setpoint, time_out):
        """Test that we can ramp the temperature using HTR_RAMP with an appropriate ramping behaviour

        """
        self.logging.info("***Test Start : Ramp rate htr_ramp")

        self.cooldown(15)

        # Set initial temperature.
        original = 45.
        self.set_temperature_check_response(original, original, timeout=600, cmd_timeout=60000)

        self.logging.info("***Test Step : Get HTR_RAMP command")

        htr_ramp_output = self.run_ramp_command(setpoint, time_out, clear_timestamps=False)

        self.logging.info("***Test Step : Check for rate")
        # Get the list of MCU Temperatures from the HTRDBG output, then verify the temperature is decreasing.
        mcu_temps = [(self.console_datetime(str(ts)), float(temp))
                     for ts, temp in re.findall(DEBUG_LOG_LINE_RE_MCU_TEMP_TIMESTAMPED, htr_ramp_output)]
        timediff = (mcu_temps[-1][0]-mcu_temps[0][0]).total_seconds()
        tempdiff = (mcu_temps[-1][1]-mcu_temps[0][1])
        rate = tempdiff / timediff
        expected_rate = (setpoint - original) / time_out

        def in_tolerance(a, b, tolerance):
            """Compare two floats and if they are equal within tolerance"""
            return abs(a - b) <= tolerance

        self.logging.info("***Test Step : Compare ramp rate {} with expected {} temp diff {} time diff {}, expected temp {} timeout {} ".format(
            rate, expected_rate, tempdiff, timediff,
            (setpoint - original),
            time_out))
        assert in_tolerance(rate, expected_rate, 0.02), "***TEST FAIL: Temperature rate was {} expected {}.".format(rate, expected_rate)

        self.logging.info("***Test Complete : Check rate of htr_ramp")

    def test_ramp_setpoint_max_valid(self):
        """Test that we can set the temperature using HTR_RAMP to 67.

        """
        self.log_start("High htr_ramp 67 accepted on CI")

        self.cooldown(15)  # Need a little extra cooldown

        self.logging.info(f"{TEST_STEP}Set initial temperature 45")
        original = 45.
        self.set_temperature_check_response(original, original, timeout=60, cmd_timeout=10000, expect_timeout=False)

        setpoint = 67.
        self.logging.info(f"{TEST_STEP}Get HTR_RAMP command")
        ramp_htr_command = ramp_instrument_temperature(setpoint, 10)

        self.logging.info(f"{TEST_STEP}Send command {ramp_htr_command}")
        self.wait_for_serial_output("RSP:{TYPE:HTR_RAMP, STATUS:OK_STATUS",
                                    wrapped_command=ramp_htr_command,
                                    error_condition=ERROR_BAD_ARGS,
                                    test_step=True,
                                    clear_timestamps=False)

        self.logging.info(f"{TEST_STEP}Turn the heater off")
        self.set_heater_temperature(None, heater_enable=False)

        self.log_complete()
