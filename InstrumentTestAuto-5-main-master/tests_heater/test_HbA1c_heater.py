"""
Testing the Heater Temperature is stable in HbA1c Assay.

This test verifies that the instrument shall wait until
the temperature has been stable at the target temperature for
at least 5 seconds before proceeding.

This test verifies that the instrument shall continue to maintain the
temperature at 42 degrees Centigrade until the heating of the strip is
no longer required.

This test verifies the following requirements:

TS-SSYSREQ-1782: The Instrument software shall execute the command GUI_SET HTR 120;

TS-SSYSREQ-1783: The Instrument software shall execute the command HTR 1 42 120000;

S-RD-DOUT-00693 HbA1c Assay Proc Spec.

"""

from __future__ import absolute_import
import itertools
import logging

from framework.application.application import enable_htr_debug_logging
from framework.assay_general.constants import WHOLE_BLOOD_FILTER, ADD_SAMPLE_INDICATOR
from framework.immuno.base_test_hba1c import BaseTestHbA1c
from framework.immuno.immuno_constants import SPSC_COMMAND_ACCEPTED, ERROR_THRESH_CHECK_FAILED, ERROR, \
    THRESH_CHECK_OK_MESSAGE
from tests_heater.base_heater import BaseHeater
from tests_heater.test_heater import DEBUG_CONDITION, ERROR_CONDITION


class TestHbA1cTemperature(BaseTestHbA1c):

    def setup(self):

        self.serial_logger = logging.getLogger("framework.test.test")
        super(TestHbA1cTemperature, self).setup_class()
        super(TestHbA1cTemperature, self).setup()

        self.base_heater = BaseHeater()

    def teardown(self):

        super(TestHbA1cTemperature, self).teardown_class()

        self.serial_logger.removeFilter(self.base_heater.serial_logger_handler)
        self.base_heater.serial_logger_handler.close()



    def _wait_for_heating_complete_heater_logging(self, check_heater_stable=False,
                                                  expected_set_point=42.):
        """
        Steps:
        - Wait for HTR 1 42 120000; to get issued (appears in the log), meaning the target temperature is 42 degrees.
        - Wait for XMSG_HTR_STABLE to be appear in log, meaning the DUT consider the temperature to be stable.
        - Make a note of each HTRDBG log message to determine the timestamps.
        - Assert that the temperature has been stable for 5s before the XMSG_HTR_STABLE has been stabilised
        - Assert that the next step in the sequence
        :param check_heater_stable: set True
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

        if check_heater_stable:
            # Disable heater debugging.
            self.wait_for_serial_output(DEBUG_CONDITION, test_step=False, error_condition=ERROR_CONDITION,
                                        wrapped_command=enable_htr_debug_logging(enable=False))

    def self_check_before_HbA1c_heater_check(self, check_heater_stable=False, check_heater_stable_maintained=False):
        """
        :param check_heater_stable: set True to test
        :param check_heater_stable_maintained: set True to test
        :return:
        """

        self._wait_for_heating_complete_heater_logging(check_heater_stable=check_heater_stable)

        if check_heater_stable_maintained:
            # Disable heater debugging.
            self.wait_for_serial_output(DEBUG_CONDITION, test_step=False, error_condition=ERROR_CONDITION,
                                        wrapped_command=enable_htr_debug_logging(enable=False))

        self._simulate_bladder_movements()

        self._wait_for_head_homed_ack()

        self._turn_off_leds()

        self.wait_for_serial_output(SPSC_COMMAND_ACCEPTED,
                                    timeout=240,
                                    error_condition=ERROR)

        self.wait_for_serial_output(THRESH_CHECK_OK_MESSAGE,
                                    test_step=False,
                                    timeout=60,
                                    error_condition=ERROR_THRESH_CHECK_FAILED)

        self.wait_for_serial_output(
            ADD_SAMPLE_INDICATOR,
            timeout=240,
            test_step=True,
        )


    def HbA1c_setup_no_patient_details_get_heater_log(self,
                                                    log_in=True,
                                                    home_screen=True,
                                                    scan_lot_file=True,
                                                    patient_id=None,
                                                    first_name=None,
                                                    last_name=None,
                                                    sample='Capillary',
                                                    ohct_filter=1,
                                                    check_heater_stable=False,
                                                    check_heater_stable_maintained=False):

        self.HbA1c_setup_with_patient_user_setup(log_in, home_screen, scan_lot_file,
                                               patient_id, first_name, last_name, sample)

        self.self_check_before_HbA1c_heater_check(check_heater_stable,check_heater_stable_maintained)

        self._add_sample()

        self._close_the_door()

        self._perform_wet_ohct_measurements(ohct_filter)


    def test_HbA1c_temperature_stable(self):

        '''HbA1c simulated system test.

        This test steps through the HbA1c process to the point of
        getting a result on screen.

        The Test requires an instrumented device and strip.

        The strip detect sample detect and fluid detect points are controlled
        via the Pi breakout, the Strip used has a scanned image of the strip
        for edge detect and a barcode for the read.

        The UI is driven via the console touch command.

        This test could be read as::

            Given the UUT is ready to measure HbA1c
            When a capillary sample is applied
            When the door is closed
            When the fluid detects are triggered
            When a suitable illumination profile is given
            Then an appropriate HbA1c result is displayed

        .. note:: This test does not validate the actual result it merely
                  registers that a result was returned.

        '''

        self.logging.info(
            '*** Test Start: HbA1c simulated system test - Temperature Stable')

        self.HbA1c_setup_no_patient_details_get_heater_log(sample='Capillary',
                                                           ohct_filter=WHOLE_BLOOD_FILTER,
                                                           check_heater_stable=True)

        verdict = self.run_HbA1c_sequence()

        self.complete_to_end()

        assert verdict, 'FAIL: HbA1c failed to generate result - Check if QOS is negative.'

        # After the test is complete we analyse the heater debug logging to extract timing and temperature values

        lines = list(itertools.chain(*[output.message.split("\n") for output in
                                       self.base_heater.serial_logger_handler.heater_debug_messages]))

        target_temperature = self.base_heater.get_target_temperature_from_script()
        self.base_heater.check_temperatures(lines, period_to_be_stable=5., expected_set_point=target_temperature)

        self.logging.info(
            '*** Test Complete: HbA1c simulated system test - Temperature Stable')


    def test_HbA1c_temperature_stable_maintained(self):
        '''This test steps through the HbA1c process to the point of
        getting a result on screen.

        The Test requires an instrumented device and strip.

        The strip detect sample detect and fluid detect points are controlled
        via the Pi breakout, the Strip used has a scanned image of the strip
        for edge detect and a barcode for the read.

        The UI is driven via the console touch command.

        This test could be read as::

            Given the UUT is ready to measure HbA1c measurement
            When a Capillary sample is applied
            When the door is closed
            When the fluid detects are triggered
            When a suitable illumination profile is given
            Then an appropriate HbA1c result is displayed

        '''

        self.logging.info(
            '*** Test Start: HbA1c simulated system test - Temperature Stable Maintained')

        self.HbA1c_setup_no_patient_details_get_heater_log(sample='Capillary',
                                                           ohct_filter=WHOLE_BLOOD_FILTER,
                                                           check_heater_stable_maintained=True)

        verdict = self.run_HbA1c_sequence()

        # After the test is complete we analyse the heater debug logging to extract timing and temperature values

        lines = list(itertools.chain(*[output.message.split("\n") for output in
                                       self.base_heater.serial_logger_handler.heater_debug_messages]))

        target_temperature = self.base_heater.get_target_temperature_from_script()
        self.base_heater.check_temperatures(lines, expected_set_point=target_temperature)

        self.complete_to_end()

        assert verdict, 'FAIL: HbA1c failed to generate result - Check if QOS is negative.'

        self.logging.info(
            '*** Test Complete: HbA1c simulated system test - Temperature Stable Maintained')

