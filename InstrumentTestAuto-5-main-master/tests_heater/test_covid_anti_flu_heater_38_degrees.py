"""

Testing the Heater Temperature is stable in Covid Antigen/Flu Assays.

This test verifies that the instrument shall wait until
the temperature has been stable at the target temperature for
at least 5 seconds before proceeding.

This test verifies that the instrument shall continue to maintain the
temperature at 38 degrees Centigrade until the heating of the strip is
no longer required.


Ref: S-RD-DOUT-00355 Assay Processing Specification For SARS-CoV-2 & Flu A/B

"""

import itertools
import logging
import re
from framework.application.application import enable_htr_debug_logging
from framework.immuno.base_test_covid_antigen_flu import BaseTestCovidAntiFlu
from tests_heater.base_heater import BaseHeater
from tests_heater.test_heater import DEBUG_CONDITION, ERROR_CONDITION

HEATER_DEBUG_LOG_LINE = re.compile(r'HTRDBG: t= ([-0-9.]+) s  T\(MCU\)= ([-0-9.]+) T\(CPLD\)= ([-0-9.]+) ' +
                                   r'meanT\(CPLD\)= ([-0-9.]+) c= ([-0-9.]+) m= ([-0-9.]+) Tset = ([-0-9.]+)')
HEATER_SET_LOG_LINE = re.compile(r'SCR---.*HTR\s1\s.*')
LOT_SCRIPT_EXTENSION = ".lsc"
SCRIPT_HEATER_PATTERN = r";HTR 1 ([0-9][0-9])"



class TestCovidAntiFluTemperature(BaseTestCovidAntiFlu):

    def setup(self):
        self.serial_logger = logging.getLogger("framework.test.test")
        self.generate_lcf_bin_files(
            file_path='covid_flu_binaries/covid_flu_38_binaries/Master_Covid_Anti_Flu_38_1000243.lct')
        super(TestCovidAntiFluTemperature, self).setup_class(nfc_tag='valid_covid_anti_flu_38_tag_1000243.txt')

        super(TestCovidAntiFluTemperature, self).setup()

        self.base_heater = BaseHeater()


    def teardown(self):

        super(TestCovidAntiFluTemperature, self).teardown_class()

        self.serial_logger.removeFilter(self.base_heater.serial_logger_handler)
        self.base_heater.serial_logger_handler.close()


    def _wait_for_heating_complete_heater_logging(self,check_heater_stable=False,expected_set_point=38.):

        """
        Steps:
        - Wait for HTR 1 38 120000; to get issued (appears in the log), meaning the target temperature is 38 degrees.
        - Wait for XMSG_HTR_STABLE to be appear in log, meaning the DUT consider the temperature to be stable.
        - Make a note of each HTRDBG log message to determine the timestamps.
        - Assert that the temperature has been stable for 5s before the XMSG_HTR_STABLE has been stabilised
        - Assert that the next step in the sequence (OHCTMOV 0).
        :param check_heater_stable: set True to test
        :param expected_set_point in degrees
        :return
        """

        # Enable heater debugging so that we can check timestamps and temperature is stable.
        self.wait_for_serial_output(DEBUG_CONDITION, test_step=False, error_condition=ERROR_CONDITION,
                                    wrapped_command=enable_htr_debug_logging())

        # Wait for the command to set heater set point is issued.
        self.wait_for_serial_output("HTR 1 %d" % int(expected_set_point), timeout=60)
        self.wait_for_serial_output("XMSG_HTR_STABLE", timeout=120)

        self._wait_for_add_sample_indication()

        # Wait for heating complete.
        self._wait_for_heating_complete()

        if check_heater_stable:
            # Disable heater debugging.
            self.wait_for_serial_output(DEBUG_CONDITION, test_step=False, error_condition=ERROR_CONDITION,
                                        wrapped_command=enable_htr_debug_logging(enable=False))


    def self_check_before_immuno_heater_check(
            self, check_heater_stable=False, check_heater_stable_maintained=False):
        """
        :param check_heater_stable: set True to test
        :param check_heater_stable_maintained: set True to test
        :return:
        """

        self._simulate_bladder_movements()

        # wait for heating complete
        self._wait_for_heating_complete_heater_logging(check_heater_stable=check_heater_stable)

        self._turn_off_leds()

        if check_heater_stable_maintained:
            # Disable heater debugging.
            self.wait_for_serial_output(DEBUG_CONDITION, test_step=False, error_condition=ERROR_CONDITION,
                                        wrapped_command=enable_htr_debug_logging(enable=False))

    def covid_anti_flu_setup_no_patient_details_get_heater_log(self,
                                                               log_in=True,
                                                               home_screen=True,
                                                               scan_lot_file=True,
                                                               patient_id=None,
                                                               first_name=None,
                                                               last_name=None,
                                                               sample='Nasal',
                                                               check_heater_stable=False,
                                                               check_heater_stable_maintained=False):

        self.covid_antigen_flu_setup_with_patient_user_setup(log_in, home_screen, scan_lot_file,
                                                             patient_id, first_name, last_name, sample)

        self.self_check_before_immuno_heater_check(check_heater_stable, check_heater_stable_maintained)

        self._add_sample_immuno()

        self._close_the_door()


    def test_covid_antigen_flu_temperature_stable(self):
        '''Covid Antigen/Flu simulated system test.

        This test steps through the Covid Antigen/Flu process to the point of
        getting a result on screen.

        The Test requires an instrumented device and strip.

        The strip detect sample detect and fluid detect points are controlled
        via the Pi breakout, the Strip used has a scanned image of the strip
        for edge detect and a barcode for the read.

        The UI is driven via the console touch command.

        This test could be read as::

            Given the UUT is ready to measure COVID
            When a nasal sample is applied
            When the door is closed
            When the fluid detects are triggered
            When a suitable illumination profile is given
            Then an appropriate COVID result is displayed

        .. note:: This test does not validate the actual result it merely
                  registers that a result was returned.

        '''

        self.logging.info(
            '*** Test Start:  Covid Antigen/Flu simulated system test')

        self.covid_anti_flu_setup_no_patient_details_get_heater_log(sample='Nasal',
                                                                    check_heater_stable=True)

        verdict = self.run_covid_antigen_flu_sequence()

        assert verdict, 'Covid Antigen/Flu failed to generate result - Check if QOS is negative.'

        self.complete_to_end()

        # After the test is complete we analyse the heater debug logging to extract timing and temperature values

        lines = list(itertools.chain(*[output.message.split("\n") for output in
                                       self.base_heater.serial_logger_handler.heater_debug_messages]))

        target_temperature = self.base_heater.get_target_temperature_from_script()
        self.base_heater.check_temperatures(lines, period_to_be_stable=5., expected_set_point=target_temperature)

        self.logging.info(
            '*** Test Complete: Covid Antigen/Flu simulated system test')

    def test_covid_antigen_flu_temperature_stable_maintained(self):
        '''This test steps through the Covid antigen/flu  process to the point of
        getting a result on screen.

        The Test requires an instrumented device and strip.

        The strip detect sample detect and fluid detect points are controlled
        via the Pi breakout, the Strip used has a scanned image of the strip
        for edge detect and a barcode for the read.

        The UI is driven via the console touch command.

        This test could be read as::

            Given the UUT is ready to measure COVID Antigen/Flu measurement
            When a nasal sample is applied
            When the door is closed
            When the fluid detects are triggered
            When a suitable illumination profile is given
            Then an appropriate COVID (antigen measurement) result is displayed

        '''

        self.logging.info(
            '*** Test Start: Covid antigen simulated system test')

        self.covid_anti_flu_setup_no_patient_details_get_heater_log(sample='Nasal',
                                                                    check_heater_stable_maintained=True)

        verdict = self.run_covid_antigen_flu_sequence()

        # After the test is complete we analyse the heater debug logging to extract timing and temperature values

        lines = list(itertools.chain(*[output.message.split("\n") for output in
                                       self.base_heater.serial_logger_handler.heater_debug_messages]))

        target_temperature = self.base_heater.get_target_temperature_from_script()
        self.base_heater.check_temperatures(lines, expected_set_point=target_temperature)

        self.complete_to_end()

        assert verdict, 'COVID failed to generate result - Check if QOS is negative.'

        self.logging.info(
            '*** Test Complete: Covid Antigen/Flu simulated system test')

