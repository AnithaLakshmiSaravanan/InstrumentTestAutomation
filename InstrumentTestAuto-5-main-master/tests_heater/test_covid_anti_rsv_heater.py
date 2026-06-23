"""

Testing the Heater Temperature is stable in Covid Antigen/RSV Assays.

This test verifies that the instrument shall wait until
the temperature has been stable at the target temperature for
at least 5 seconds before proceeding.

This test verifies that the instrument shall continue to maintain the
temperature at  42 degrees Centigrade until the heating of the strip is
no longer required.


Ref: S-RD-DOUT-00552, SARS-CoV-2 & RSV Assay Processing Specification.

"""
from __future__ import absolute_import
import itertools
import logging

from framework.application.application import enable_htr_debug_logging
from framework.immuno.base_test_covid_antigen_rsv import BaseTestCovidAntiRSV
from tests_heater.base_heater import BaseHeater
from tests_heater.test_heater import DEBUG_CONDITION, ERROR_CONDITION


class TestCovidAntiRSVTemperature(BaseTestCovidAntiRSV):

    def setup(self):
        self.serial_logger = logging.getLogger("framework.test.test")

        super(TestCovidAntiRSVTemperature, self).setup_class()
        super(TestCovidAntiRSVTemperature, self).setup()

        self.base_heater = BaseHeater()


    def teardown(self):

        super(TestCovidAntiRSVTemperature, self).teardown_class()

        self.serial_logger.removeFilter(self.base_heater.serial_logger_handler)
        self.base_heater.serial_logger_handler.close()


    def _wait_for_heating_complete_heater_logging(self, check_heater_stable=False, expected_set_point=42.) :

        """
        Steps:
        - Wait for HTR 1 42 120000; to get issued (appears in the log), meaning the target temperature is 42 degrees.
        - Wait for XMSG_HTR_STABLE to be appear in log, meaning the DUT consider the temperature to be stable.
        - Make a note of each HTRDBG log message to determine the timestamps.
        - Assert that the temperature has been stable for 5s before the XMSG_HTR_STABLE has been stabilised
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

        # Wait for heating complete.
        self._wait_for_heating_complete()

        if check_heater_stable :
            # Disable heater debugging.
            self.wait_for_serial_output(DEBUG_CONDITION, test_step=False, error_condition=ERROR_CONDITION,
                                        wrapped_command=enable_htr_debug_logging(enable=False))


    def self_heater_check(self, check_heater_stable=False, check_heater_stable_maintained=False) :
        """
        :param check_heater_stable: set True to test
        :param check_heater_stable_maintained: set True to test
        :return:
        """
        # wait for heating complete
        self._wait_for_heating_complete_heater_logging(check_heater_stable=check_heater_stable)

        if check_heater_stable_maintained:
            # Disable heater debugging.
            self.wait_for_serial_output(DEBUG_CONDITION, test_step=False, error_condition=ERROR_CONDITION,
                                        wrapped_command=enable_htr_debug_logging(enable=False))


    def covid_anti_rsv_setup_no_patient_details_get_heater_log(self,
                                                               log_in=True,
                                                               home_screen=True,
                                                               scan_lot_file=True,
                                                               patient_id=None,
                                                               first_name=None,
                                                               last_name=None,
                                                               sample='Nasal',
                                                               check_heater_stable=False,
                                                               check_heater_stable_maintained=False):

        self.covid_antigen_rsv_setup_with_patient_user_setup(log_in, home_screen, scan_lot_file,
                                                             patient_id, first_name, last_name, sample)

        self.self_heater_check(check_heater_stable, check_heater_stable_maintained)

        self.self_check_before_covid_antigen_rsv()

        self._add_sample_immuno()

        self._close_the_door()


    def test_covid_antigen_rsv_temperature_stable(self) :
        '''Covid Antigen/RSV simulated system test.

        This test steps through the Covid Antigen/RSV process to the point of
        getting a result on screen.

        The Test requires an instrumented device and strip.

        The strip detect sample detect and fluid detect points are controlled
        via the Pi breakout, the Strip used has a scanned image of the strip
        for edge detect and a barcode for the read.

        The UI is driven via the console touch command.

        This test could be read as::

            Given the UUT is ready to measure COVID Ag/RSV
            When a nasal sample is applied
            When the door is closed
            When the fluid detects are triggered
            When a suitable illumination profile is given
            Then an appropriate COVID result is displayed

        .. note:: This test does not validate the actual result it merely
                  registers that a result was returned.

        '''

        self.logging.info('*** Test Start:  Covid Antigen/RSV simulated system test - Temperature Stable')

        self.covid_anti_rsv_setup_no_patient_details_get_heater_log(sample='Nasal',
                                                                    check_heater_stable=True)

        verdict = self.run_covid_antigen_rsv_sequence()

        self.complete_to_end()

        assert verdict, 'Covid Antigen/RSV failed to generate result - Check if QOS is negative.'

        # After the test is complete we analyse the heater debug logging to extract timing and temperature values

        lines = list(itertools.chain(*[output.message.split("\n") for output in
                                       self.base_heater.serial_logger_handler.heater_debug_messages]))

        target_temperature = self.base_heater.get_target_temperature_from_script()
        self.base_heater.check_temperatures(lines, period_to_be_stable=5., expected_set_point=target_temperature)

        self.logging.info('*** Test Complete: Covid Antigen/RSV simulated system test - Temperature Stable')


    def test_covid_antigen_rsv_temperature_stable_maintained(self) :
        '''This test steps through the Covid antigen/rsv  process to the point of
        getting a result on screen.

        The Test requires an instrumented device and strip.

        The strip detect sample detect and fluid detect points are controlled
        via the Pi breakout, the Strip used has a scanned image of the strip
        for edge detect and a barcode for the read.

        The UI is driven via the console touch command.

        This test could be read as::

            Given the UUT is ready to measure COVID Antigen/rsv measurement
            When a nasal sample is applied
            When the door is closed
            When the fluid detects are triggered
            When a suitable illumination profile is given
            Then an appropriate COVID Ag and RSV result is displayed

        '''

        self.logging.info('*** Test Start: Covid antigen/RSV simulated system test - Temperature Stable Maintained')

        self.covid_anti_rsv_setup_no_patient_details_get_heater_log(sample='Nasal',
                                                                    check_heater_stable_maintained=True)

        verdict = self.run_covid_antigen_rsv_sequence()

        # After the test is complete we analyse the heater debug logging to extract timing and temperature values

        lines = list(itertools.chain(*[output.message.split("\n") for output in
                                       self.base_heater.serial_logger_handler.heater_debug_messages]))

        target_temperature = self.base_heater.get_target_temperature_from_script()
        self.base_heater.check_temperatures(lines, expected_set_point=target_temperature)

        self.complete_to_end()

        assert verdict, 'COVID Ag/RSV failed to generate result - Check if QOS is negative.'

        self.logging.info('*** Test Complete: Covid antigen/RSV simulated system test - Temperature Stable Maintained')
