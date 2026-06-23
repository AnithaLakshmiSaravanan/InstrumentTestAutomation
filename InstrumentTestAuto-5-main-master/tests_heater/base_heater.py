from __future__ import absolute_import
import logging
import re
from logging import Filter
from logging import Handler

from framework.assay_general.base_test_general import BaseTestGeneral
from framework.assay_general.constants import LOT_FILE_NUMBER


HEATER_DEBUG_LOG_LINE = re.compile(r'HTRDBG: t= ([-0-9.]+) s  T\(MCU\)= ([-0-9.]+) T\(CPLD\)= ([-0-9.]+) meanT\(CPLD\)= ([-0-9.]+) meanT\(MCU\)= ([-0-9.]+) c= ([-0-9.]+) m= ([-0-9.]+) Tset = ([-0-9.]+)')
LOT_SCRIPT_EXTENSION = ".lsc"
SCRIPT_HEATER_PATTERN = r";HTR 1 ([0-9][0-9])"


class _SerialLogHeaterDebugFilter(Filter):
    """ Filters log messages so that we can inspect heater debug messages.
    """

    def filter(self, record):
        # Note that a message may contain multiple HTRDBG lines.
        return (HEATER_DEBUG_LOG_LINE.search(record.message) or
                "HTR 1" in record.message or
                "XMSG_HTR_STABLE" in record.message)


class _SerialLogHeaterDebugHandler(Handler):
    """ Handles log messages so that we can inspect heater debug messages.
    """

    def __init__(self):
        """
        """
        super(_SerialLogHeaterDebugHandler, self).__init__()
        self.heater_debug_messages = []

    def emit(self, record):
        self.heater_debug_messages.append(record)



class BaseHeater(BaseTestGeneral):
    HEATER_SET_LOG_LINE = re.compile(r'SCR---.*HTR\s1\s.*')

    def __init__(self) :
        super(BaseHeater, self).__init__()
        self.serial_logger = logging.getLogger("framework.test.test")
        self.serial_logger_handler = _SerialLogHeaterDebugHandler()
        self.serial_logger_filter = _SerialLogHeaterDebugFilter()
        self.serial_logger_handler.addFilter(self.serial_logger_filter)
        self.serial_logger.addHandler(self.serial_logger_handler)


    def get_target_temperature_from_script(self):

        script_filename = str(LOT_FILE_NUMBER) + LOT_SCRIPT_EXTENSION
        lot_content = self.print_script_file(script_filename)
        temp_from_script = int(re.findall(SCRIPT_HEATER_PATTERN, lot_content)[0])
        target_temperature = float(temp_from_script)
        self.logging.info("The script set temperature is {}".format(target_temperature))

        return target_temperature

    def check_temperatures(self, lines, period_to_be_stable=None, time_to_wait_for=120.,
                           temperature_tolerance_degrees=1., expected_set_point=35.):
        """ Checks that average temperatures in log lines are within expected tolerance.
        :param lines: list of log lines to be analysed (assumed to be in time order)
        :param period_to_be_stable: period over which temperature should be stable
        :param time_to_wait_for: timeout for reaching stability
        :param temperature_tolerance_degrees
        :param expected_set_point
        :return: None
        """

        # Now analyse the heater debug logging to extract timing and temperature values;

        self.logging.info("Length of output: %d" % len(lines))

        block_start_found = False
        first_time = None
        last_time = None
        most_recent_time = None
        stable_time = None
        temperatures = []
        for h_line in lines:
            htr_dbg_line_match = HEATER_DEBUG_LOG_LINE.search(h_line)
            if htr_dbg_line_match:
                match_groups = htr_dbg_line_match.groups()

                most_recent_time = float(match_groups[0])

                # We take the MCU value for the temperature.
                temperatures.append((float(match_groups[0]), float(match_groups[1])))

            htr_set_line_match = self.HEATER_SET_LOG_LINE.search(h_line)
            if htr_set_line_match:
                if not block_start_found:  # Grab the last timestamp as first
                    first_time = most_recent_time
                    self.logging.info("first_time: " + str(first_time))
                    block_start_found = True

            elif "XMSG_HTR_STABLE" in h_line:
                stable_time = most_recent_time
                self.logging.info("stable_time {}".format(stable_time))

        assert stable_time is not None, "XMSG_HTR_STABLE not seen after command \"HTR 1 %d\"" % int(expected_set_point)

        if period_to_be_stable is not None:
            # Check that we waited sufficiently long.

            last_time = temperatures[-1][0]

            # Check that we waited sufficiently long.
            self.logging.info("Time when HTR command is called: %f" % float(first_time))
            self.logging.info("Time when HTR command is complete: %f" % last_time)
            self.logging.info("Time to stable: %f" % (stable_time - first_time))

            self.logging.info("Actual waited time: %f" % (last_time - first_time))

            assert time_to_wait_for >= (last_time - first_time), \
                "ERROR: Heating not completed within {}".format(time_to_wait_for)

        # Get the temperatures during the last 5 seconds and check that they are stable around the set point during that
        # period.

        if period_to_be_stable is not None:
            temperatures_to_assess = [tmp for t, tmp in temperatures if t > (stable_time - period_to_be_stable)]
        else:
            temperatures_to_assess = [tmp for t, tmp in temperatures if t >= stable_time]

        max_temperature = max(temperatures_to_assess)
        self.logging.info("Maximum reported temperature: %f" % max_temperature)
        min_temperature = min(temperatures_to_assess)
        self.logging.info("Minimum reported temperature: %f" % min_temperature)

        if period_to_be_stable is not None:
            error_message = ("Expected temperature {}  in last {} seconds should be within 1 degree C "
                             "of the measured temperatures"
                             .format(expected_set_point, period_to_be_stable)
                             )
        else:
            error_message = ("Expected temperature {} in last {} seconds  should be within 1 degree C "
                             "of the measured temperatures"
                             .format(expected_set_point, period_to_be_stable)
                             )

        # Since we are measuring the temperature from a real sensor we use the standard deviation as an indication of
        # where the true temperature is and ensure that spread is within the tolerance specified in the specification.

        set_point_min = expected_set_point - temperature_tolerance_degrees
        self.logging.info("Set point min: %f" % set_point_min)
        set_point_max = expected_set_point + temperature_tolerance_degrees
        self.logging.info("Set point max: %f" % set_point_max)

        assert (set_point_min < min_temperature < set_point_max) and \
               (set_point_min < max_temperature < set_point_max), error_message
