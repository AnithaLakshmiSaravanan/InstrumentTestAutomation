"""

Testing the Heater Temperature is stable in DDIMER Assays.

This test verifies that the instrument shall wait until the
the temperature has been stable at the target temperature for
at least 5 seconds before proceeding.

This test verifies that the instrument shall continue to maintain the
temperature at  42 degrees Centigrade until the heating of the strip is 
no longer required.

This test verifies DDAP 018 and 021.

Ref: S-RD-DOUT-00141 D-dimer Assay Proc Spec.

"""

from __future__ import absolute_import
import itertools
import logging

from framework.application.application import enable_htr_debug_logging
from framework.assay_general.constants import WHOLE_BLOOD_FILTER, HEATER_MONITOR_COMMAND_COMPLETE
from framework.immuno.base_test_ddimer import BaseTestDDimer
from tests_heater.base_heater import BaseHeater
from tests_heater.test_heater import DEBUG_CONDITION, ERROR_CONDITION


class TestDdimerTemperature(BaseTestDDimer):

    @classmethod
    def setup_class(cls):
        pass  # The normal setup procedure will be performed for every test

    @classmethod
    def teardown_class(cls):
        pass  # the normal teardown procedure will be performed for every test

    def setup(self):

        self.serial_logger = logging.getLogger("framework.test.test")
        super(TestDdimerTemperature, self).setup_class()
        super(TestDdimerTemperature, self).setup()

        self.base_heater = BaseHeater()

    def teardown(self):

        super(TestDdimerTemperature, self).teardown_class()

        self.serial_logger.removeFilter(self.base_heater.serial_logger_handler)
        self.base_heater.serial_logger_handler.close()


    def _wait_for_heating_complete_heater_logging(self, expected_set_point=42.):
        """
        DDAP-018 - The instrument shall wait until the temperature has been stable at the target temperature for at
        least 5 second before proceeding.
        The following is based on steps 14 and 15 of the Assay Specific Workflow in section 5.3.3 of S_RD-DOUT-00141.
        - Wait for HTR 1 42 120000; to get issued (appears in the log), meaning the target temperature is 42 degrees.
        - Wait for XMSG_HTR_STABLE to be appear in log, meaning the DUT consider the temperature to be stable.
        - Make a note of each HTRDBG log message to determine the timestamps.
        - Starting from the first one until the time increments beyond 55 seconds (DDAP-020) from the first log message
          after XMSG_HTR_STABLE assert that over those final 5 seconds the temperature remains stable.
        :param int - expected_set_point in degrees
        :return bool - waiting for heating complete successful
        """

        # Enable heater debugging so that we can check timestamps and temperature is stable.
        self.wait_for_serial_output(DEBUG_CONDITION, test_step=False, error_condition=ERROR_CONDITION,
                                    wrapped_command=enable_htr_debug_logging())

        # Wait for the command to set heater set point is issued.
        self.wait_for_serial_output("HTR 1 %d" % int(expected_set_point), timeout=60)
        self.wait_for_serial_output("XMSG_HTR_STABLE", timeout=120)

        # Wait for heating complete.
        output = self.wait_for_serial_output(HEATER_MONITOR_COMMAND_COMPLETE,
                                             timeout=135,
                                             test_step=True)
        
        return output
                
                
    def self_check_before_ddimer_heater_check(
            self, check_heater_stable_ddap_018=False, check_heater_stable_ddap_021=False):
        """
        :param check_heater_stable_ddap_018: set True to test DDAP-018
        :param check_heater_stable_ddap_021: set True to test DDAP-021
        :return:
        """
        
        # wait for heating complete
        verdict = self._wait_for_heating_complete_heater_logging()
        
        assert verdict, 'ERROR: Heating did not complete successfully.'

        self._simulate_bladder_movements()
        
        if check_heater_stable_ddap_018:
            # Disable heater debugging.
            self.wait_for_serial_output(DEBUG_CONDITION, test_step=False, error_condition=ERROR_CONDITION,
                                        wrapped_command=enable_htr_debug_logging(enable=False))
                
        self._wait_for_head_homed_ack()

        self._turn_off_leds()

        self._wait_for_add_sample_indication()
        
        if check_heater_stable_ddap_021:
            # Disable heater debugging.
            self.wait_for_serial_output(DEBUG_CONDITION, test_step=False, error_condition=ERROR_CONDITION,
                                        wrapped_command=enable_htr_debug_logging(enable=False))
        
        
    def ddimer_setup_no_patient_details_get_heater_log(self,
                                                       log_in=True,
                                                       home_screen=True,
                                                       scan_lot_file=True,
                                                       patient_id=None,
                                                       first_name=None,
                                                       last_name=None,
                                                       sample='Plasma',
                                                       ohct_filter=1,
                                                       check_heater_stable_ddap_018=False,
                                                       check_heater_stable_ddap_021=False):
        
        self.ddimer_setup_with_patient_user_setup(log_in, home_screen, scan_lot_file,
                                                  patient_id, first_name, last_name,
                                                  sample)

        self.self_check_before_ddimer_heater_check(check_heater_stable_ddap_018,
                                                   check_heater_stable_ddap_021)
        
        self._add_sample_immuno()

        self._close_the_door()
        
        self._perform_wet_ohct_measurements(ohct_filter)
            
        self._simulate_fluid_mov_in_channels_to_target_A_and_B()
        

    def test_DDIMER_temperature_ddap_018(self):
        '''DDIMER simulated system test.
        This test steps through the DDIMER process to the point of
        getting a result on screen.
        
        The Test requires an instrumented device and strip.
        
        The strip detect sample detect and fluid detect points are controlled
        via the Pi breakout, the Strip used has a scanned image of the strip
        for edge detect and a barcode for the read.
        
        The UI is driven via the console touch command.
        
        This test could be read as::
            Given the UUT is ready to measure DDIMER
            When a sample is applied
            When the door is closed
            When the fluid detects are triggered
            When a suitable illumination profile is given
            Then an appropriate DDIMER result is displayed
            
        DDAP-018 - The instrument shall wait until the temperature has been stable at the target temperature for at
        least 5 second before proceeding.

        - Wait for HTR 1 42 120000 to get issued (appears in the log).
        - Wait for XMSG_HTR_STABLE to be appear in log.
        - Make a note of each HTRDBG log message to determine the timestamps.
        - Starting from the first one until the time increments beyond 55 seconds (DDAP-020) from the first log message
          after XMSG_HTR_STABLE assert that over those 5 seconds the temperature remains stable.
        - Assert that the next step in the sequence (move optical head).
        .. note:: This test does not validate the actual result it merely
                  registers that a result was returned.
        '''

        self.logging.info(
            '*** Test Start: DDIMER simulated system test - Verifying DDAP 018.')

        self.ddimer_setup_no_patient_details_get_heater_log(sample='Capillary',
                                                            ohct_filter=WHOLE_BLOOD_FILTER,
                                                            check_heater_stable_ddap_018=True)

        verdict = self.run_ddimer_sequence()

        # Now analyse the heater debug logging to extract timing and temperature values; not that values of c and m are
        # not reported in sufficient detail to be useful for our purposes.
        lines = list(itertools.chain(*[output.message.split("\n") for output in
                                       self.base_heater.serial_logger_handler.heater_debug_messages]))

        target_temperature = self.base_heater.get_target_temperature_from_script()
        
        self.base_heater.check_temperatures(lines, period_to_be_stable=5., expected_set_point=target_temperature)

        self.complete_to_end()

        assert verdict, 'DDIMER failed to generate result - Check if QOS is negative.'

        self.logging.info(
            '*** Test Complete: DDIMER simulated system test - Verifying DDAP 018.')
        

    def test_DDIMER_temperature_ddap_021(self):
        '''DDIMER simulated system test.
        This test steps through the DDIMER process to the point of
        getting a result on screen.
         
        The Test requires an instrumented device and strip.
         
        The strip detect sample detect and fluid detect points are controlled
        via the Pi breakout, the Strip used has a scanned image of the strip
        for edge detect and a barcode for the read.
         
        The UI is driven via the console touch command.
         
        This test could be read as::
            Given the UUT is ready to measure DDIMER
            When a sample is applied
            When the door is closed
            When the fluid detects are triggered
            When a suitable illumination profile is given
            Then an appropriate DDIMER result is displayed
             
        DDAP-021 - The instrument shall continue to maintain the temperature at 42 +/- 1 degrees Centigrade until the
        heating of the strip is no longer required.
        .. note:: This test does not validate the actual result it merely
                  registers that a result was returned.
        '''
 
        self.logging.info(
            '*** Test Start: DDIMER simulated system test - Verifying DDAP 021.')
 
        self.ddimer_setup_no_patient_details_get_heater_log(sample='Capillary',
                                                            ohct_filter=WHOLE_BLOOD_FILTER,
                                                            check_heater_stable_ddap_021=True)
 
        verdict = self.run_ddimer_sequence()

        lines = list(itertools.chain(*[output.message.split("\n") for output in
                                       self.base_heater.serial_logger_handler.heater_debug_messages]))
         
        target_temperature = self.base_heater.get_target_temperature_from_script()
          
        self.base_heater.check_temperatures(lines, expected_set_point=target_temperature)
 
        self.complete_to_end()

        assert verdict, 'DDIMER failed to generate result - Check if QOS is negative.'
 
        self.logging.info(
            '*** Test Complete: DDIMER simulated system test - Verifying DDAP 021.')
