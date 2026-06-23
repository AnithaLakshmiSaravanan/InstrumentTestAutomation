"""
Testing the Heater Temperature is stable in CRP Assay.

This test verifies that the instrument shall wait until
the temperature has been stable at the target temperature for
at least 5 seconds before proceeding.

This test verifies that the instrument shall continue to maintain the
temperature at 35 degrees Centigrade until the heating of the strip is
no longer required.

This test verifies the following requirements:

V5P2-SSYSREQ-20858: The instrument shall only allow a test to be performed if the ambient temperature
(inside the instrument) is within the operational range of the instrument.

V5P2-SSYSREQ-20869: The instrument shall abort the test and indicate an error if the ambient temperature inside the
meter is higher than the maximum ambient temperature indicated in the Lot Calibration File.


Ref: S-RD-DOUT-00166 CRP Assay Processing Requirements

"""

from __future__ import absolute_import
import itertools
import logging

from framework.application.application import enable_htr_debug_logging
from framework.immuno.base_test_crp import BaseTestCRP
from framework.immuno.immuno_constants import SPSC_COMMAND_ACCEPTED, ERROR_THRESH_CHECK_FAILED, ERROR, \
    THRESH_CHECK_OK_MESSAGE
from tests_heater.base_heater import BaseHeater
from tests_heater.test_heater import DEBUG_CONDITION, ERROR_CONDITION





class TestCRPTemperature(BaseTestCRP):

    def setup(self):

        self.serial_logger = logging.getLogger("framework.test.test")
        super(TestCRPTemperature, self).setup_class()
        super(TestCRPTemperature, self).setup()

        self.base_heater = BaseHeater()

    def teardown(self):

        super(TestCRPTemperature, self).teardown_class()

        self.serial_logger.removeFilter(self.base_heater.serial_logger_handler)
        self.base_heater.serial_logger_handler.close()



    def _wait_for_heating_complete_heater_logging(self, check_heater_stable=False,
                                                  expected_set_point=35.):
        """
        Steps:
        - Wait for HTR 1 35 120000; to get issued (appears in the log), meaning the target temperature is 35 degrees.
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

    def self_check_before_crp_heater_check(self, check_heater_stable=False, check_heater_stable_maintained=False):
        """
        For V5P2-SSYSREQ-20858:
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

        self._wait_for_add_sample_indication()


    def CRP_setup_no_patient_details_get_heater_log(self,
                                                    log_in=True,
                                                    home_screen=True,
                                                    scan_lot_file=True,
                                                    patient_id=None,
                                                    first_name=None,
                                                    last_name=None,
                                                    sample='Plasma',
                                                    ohct_filter=1,
                                                    check_heater_stable=False,
                                                    check_heater_stable_maintained=False):

        self.crp_setup_with_patient_user_setup(log_in, home_screen, scan_lot_file,
                                               patient_id, first_name, last_name, sample)

        self.self_check_before_crp_heater_check(check_heater_stable,check_heater_stable_maintained)

        self._add_sample()

        self._close_the_door()

        self._perform_wet_ohct_measurements(ohct_filter)

        self._simulate_fluid_mov_in_channels_to_target_A_and_B_and_C()


    def test_CRP_temperature_stable(self):

        '''CRP simulated system test.

        This test steps through the CRP process to the point of
        getting a result on screen.

        The Test requires an instrumented device and strip.

        The strip detect sample detect and fluid detect points are controlled
        via the Pi breakout, the Strip used has a scanned image of the strip
        for edge detect and a barcode for the read.

        The UI is driven via the console touch command.

        This test could be read as::

            Given the UUT is ready to measure CRP
            When a plasma sample is applied
            When the door is closed
            When the fluid detects are triggered
            When a suitable illumination profile is given
            Then an appropriate CRP result is displayed

        .. note:: This test does not validate the actual result it merely
                  registers that a result was returned.

        '''

        self.logging.info(
            '*** Test Start: CRP simulated system test')

        self.CRP_setup_no_patient_details_get_heater_log(sample='Plasma', check_heater_stable=True)

        verdict = self.run_crp_sequence()

        self.complete_to_end()

        assert verdict, 'CRP failed to generate result - Check if QOS is negative.'

        # After the test is complete we analyse the heater debug logging to extract timing and temperature values

        lines = list(itertools.chain(*[output.message.split("\n") for output in
                                       self.base_heater.serial_logger_handler.heater_debug_messages]))

        target_temperature = self.base_heater.get_target_temperature_from_script()
        self.base_heater.check_temperatures(lines, period_to_be_stable=5., expected_set_point=target_temperature)

        self.logging.info(
            '*** Test Complete: CRP simulated system test')


    def test_CRP_temperature_stable_maintained(self):
        '''This test steps through the CRP process to the point of
        getting a result on screen.

        The Test requires an instrumented device and strip.

        The strip detect sample detect and fluid detect points are controlled
        via the Pi breakout, the Strip used has a scanned image of the strip
        for edge detect and a barcode for the read.

        The UI is driven via the console touch command.

        This test could be read as::

            Given the UUT is ready to measure CRP measurement
            When a plasma sample is applied
            When the door is closed
            When the fluid detects are triggered
            When a suitable illumination profile is given
            Then an appropriate CRP result is displayed

        '''

        self.logging.info(
            '*** Test Start: CRP simulated system test')

        self.CRP_setup_no_patient_details_get_heater_log(sample='Plasma', check_heater_stable_maintained=True)

        verdict = self.run_crp_sequence()

        # After the test is complete we analyse the heater debug logging to extract timing and temperature values

        lines = list(itertools.chain(*[output.message.split("\n") for output in
                                       self.base_heater.serial_logger_handler.heater_debug_messages]))

        target_temperature = self.base_heater.get_target_temperature_from_script()
        self.base_heater.check_temperatures(lines, expected_set_point=target_temperature)

        self.complete_to_end()

        assert verdict, 'CRP failed to generate result - Check if QOS is negative.'

        self.logging.info(
            '*** Test Complete: CRP simulated system test')

