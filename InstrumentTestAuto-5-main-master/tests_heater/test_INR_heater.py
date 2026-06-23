"""
Adapted from test_DDIMER_heater.py on the 20th April 2020

Testing that the temperature is controlled during the INR assay.

This test verifies INRP 018 and 021.

Doc. Ref. : S-RD-DOUT-00080 INR Assay Proc Spec

INRP-18: The instrument shall wait until the temperature has been stable at the target temperature 
for at least 5 seconds before proceeding.
Stable temperature is defined as at target +/- 1 degree Centigrade

INRP-020:The instrument shall continue to maintain the temperature at 36 +/- 1 degrees Centigrade until 
the heating of the strip is no longer required (Flow Chart ref 66).

This test verifies that the instrument shall continue to maintain the
temperature at  36 degrees Centigrade until the heating of the strip is 
no longer required, with a tolerance of 1 degree C


@author: LM
"""

from __future__ import absolute_import
import itertools

from framework.GPIO.gpio_constants import LED_LOOKUP
from framework.GPIO.servo_driver import set_OHCT_position
from framework.application.application import enable_htr_debug_logging
from framework.assay_general.constants import HEATER_STABLE_MESSAGE, HEAD_HOMED_ACK, WHOLE_BLOOD_FILTER, REVIEW_STATE, \
    SPECTRO_SCAN_CHANNEL, TEST_SAVE_AND_UPLOAD, ERROR_INVALID_SAMPLE
from framework.inr.base_test_inr import BaseTestInr
from framework.inr.inr_constants import DIGIPOT_VALUES, LOWER_INR_TIMES, LED_INITIAL_DROP, REALTIME_CT_NOT_FOUND, \
    REALTIME_CLOT, INR_LED_INTENSITY_SHIFT
from tests_heater.base_heater import BaseHeater
from tests_heater.test_heater import DEBUG_CONDITION, ERROR_CONDITION


class TestInrTemperature(BaseTestInr):

    def setup(self):

        super(TestInrTemperature, self).setup_class()
        super(TestInrTemperature, self).setup()

        self.base_heater = BaseHeater()

    def teardown(self):

        super(TestInrTemperature, self).teardown_class()

        self.base_heater.serial_logger.removeFilter(self.base_heater.serial_logger_handler)
        self.base_heater.serial_logger_handler.close()

    def _wait_for_heating_complete_heater_logging(self, check_heater_stable_inrp_018=False, expected_set_point=36.):
        """
        INRP-018 - The instrument shall wait until the temperature has been stable at the target temperature for at
        least 5 second before proceeding.
        - Wait for HTR 1 36; to get issued (appears in the log), meaning the target temperature is 36 degrees.
        - Wait for XMSG_HTR_STABLE to be appear in log, meaning the DUT consider the temperature to be stable.
        - Make a note of each HTRDBG log message to determine the timestamps.
        - Verify that the temperature has been stable for the last 5s before printing 
          XMSG_HTR_STABLE 
        - Assert that the next step in the sequence (OHCTMOV 0).
        :param check_heater_stable_inrp_018: set True to test INRP-018 and False to test INRP-020
        :param expected_set_point in degrees
        :return
        """

        # Enable heater debugging so that we can check timestamps and temperature is stable.
        self.wait_for_serial_output(DEBUG_CONDITION, test_step=False, error_condition=ERROR_CONDITION,
                                    wrapped_command=enable_htr_debug_logging())

        # Wait for the command to set heater set point is issued.
        self.wait_for_serial_output("HTR 1 %d" % int(expected_set_point), timeout=60)
        self.wait_for_serial_output(HEATER_STABLE_MESSAGE, timeout=30)

        # Wait for heating complete.
        self._wait_for_heating_complete()

        if check_heater_stable_inrp_018:
            # Disable heater debugging.
            self.wait_for_serial_output(DEBUG_CONDITION, test_step=False, error_condition=ERROR_CONDITION,
                                        wrapped_command=enable_htr_debug_logging(enable=False))

    def inr_setup_no_patient_details_get_heater_log(self, check_heater_stable_inrp_018=False):

        self.inr_setup_with_patient_details_no_fluid_move_get_heater_log(
            check_heater_stable_inrp_018=check_heater_stable_inrp_018)

        # This is the 2nd mov after fluid is already at pos 1
        self._move_fluid_to_position_2()

    def inr_setup_with_patient_details_no_fluid_move_get_heater_log(self, initial_drop=True,
                                                                    check_heater_stable_inrp_018=False):

        self.inr_setup_with_patient_user_setup()

        self.self_check_before_inr_get_heater_log(check_heater_stable_inrp_018=check_heater_stable_inrp_018)

        self._add_sample()

        self._close_the_door()

        self._wait_for_spectro_scan_indication()

        # For a normal light profile an initial drop is needed
        # For a flat beginning of the light profile no initial drop is needed.
        if initial_drop:
            self._turn_on_led_for_edge_detect(LED_INITIAL_DROP)

        self.sleep(0.4)

        self._wait_for_fluid_move_indication()

        self._move_fluid_to_position_1()

    def run_inr_sequence_with_ohct_get_heater_log(self, digipot_values, inr_set, ohct_filter):

        '''Run the INR simulated clot reaction on the instrumented strip

            :param list digipot_values: values to set led luminance

            :param list inr_set: list of intervals for each loop

            :return bool valid_read: INR result generated sucessfully
            @param ohct_filter:
        '''

        clot_time_check = {"valid": False, "CT": False, "AQUIS": False}
        inr_check = {"valid": False, "INR": False}
        position = 1

        def check_for_CT_Result(clot_time_check, last_buffer):
            raw_result = self.get_serial_buffer()
            break_loop = False

            if raw_result is not None and len(raw_result) > 0:

                msg = raw_result.replace(last_buffer, '')
                if len(msg) > 0:
                    self.logging.info(msg)

                if REVIEW_STATE in raw_result:
                    break_loop = True

                if REALTIME_CT_NOT_FOUND in raw_result:
                    msg = '{} found'.format(REALTIME_CT_NOT_FOUND)
                    self.logging.info(msg)
                    break_loop = True

                elif REALTIME_CLOT in raw_result:
                    msg = '{} found'.format(REALTIME_CLOT)
                    self.logging.info(msg)
                    clot_time_check["CT"] = True

                    self.wait_for_serial_output("HTR 0", timeout=15, test_step=True)
                    self.wait_for_serial_output(DEBUG_CONDITION, test_step=False, error_condition=ERROR_CONDITION,
                                            wrapped_command=enable_htr_debug_logging(enable=False))

                if SPECTRO_SCAN_CHANNEL in raw_result:
                    msg = '{} found'.format(SPECTRO_SCAN_CHANNEL)
                    self.logging.info(msg)
                    clot_time_check["AQUIS"] = True

                if clot_time_check["CT"] and clot_time_check["AQUIS"]:
                    self.logging.info('CT and AQUIS Found')
                    clot_time_check["valid"] = True
                    break_loop = True

            return break_loop, clot_time_check

        def check_for_INR_Result(inr_check):
            raw_result = self.wait_for_serial_output(TEST_SAVE_AND_UPLOAD,
                                                     timeout=50,
                                                     test_step=False,
                                                     error_condition=ERROR_INVALID_SAMPLE)

            set_OHCT_position(1)

            if not raw_result:
                self.logging.info('ERROR: INVALID SAMPLE APPLIED')
                return inr_check

            if raw_result is not None and len(raw_result) > 0:
                data = raw_result.replace("\r", "").split("\n")
                for line in data:
                    if "INR Raw" in line:
                        inr_check["INR"] = True
                        val = line.split("INR Raw: ")[1]
                        if val != '0.000' and val != 'nan':
                            inr_check["valid"] = True
                            break

            return inr_check

        if ohct_filter in range(1, 5):
            self.logging.info('ohct_filter in valid range')
            position = ohct_filter
        else:
            self.logging.info('ohct_filter not in valid range')

        set_OHCT_position(1)
        set_OHCT_position(position)

        intensity_shift = INR_LED_INTENSITY_SHIFT

        self.logging.info('Running INR Sequence')
        last_buffer = ''

        try:
            for indx, val in enumerate(digipot_values):

                loop_time = inr_set[indx]
                msg = 'Sleep for {!s}s'.format(loop_time)
                self.logging.info(msg)
                last_buffer = self.sleep(loop_time)
                write_val = int(val) + intensity_shift
                msg = 'Set L.E.D. output to {!s}'.format(write_val)
                self.logging.debug(msg)
                self.strip.write_pot(LED_LOOKUP["LED_0"], write_val)

                break_loop, clot_time_check = check_for_CT_Result(clot_time_check, last_buffer)
                last_buffer = ''

                if break_loop:
                    break
        except:
            raise

        if not clot_time_check["valid"]:
            self.sleep(0.5)
            _b, clot_time_check = check_for_CT_Result(clot_time_check, last_buffer)

        if clot_time_check["valid"]:
            inr_check = check_for_INR_Result(inr_check)
        else:
            self.logging.info('ERROR: CLOT TIME NOT FOUND')
            return clot_time_check["valid"]

        msg = 'GOT A VALID INR READ=: {}'.format(inr_check["valid"])
        self.logging.info(msg)
        return inr_check["valid"]

    def self_check_before_inr_get_heater_log(self, check_heater_stable_inrp_018=False):

        # wait for heating complete
        self._wait_for_heating_complete_heater_logging(check_heater_stable_inrp_018=check_heater_stable_inrp_018)

        self.simulate_strip_movements_until_log_event(HEAD_HOMED_ACK, 90, test_step=True)

        self._wait_for_edge_detect()

        self._turn_off_led_after_edge_detect()

        self._wait_for_add_sample_indication()

    def test_INR_temperature_inr_018(self):
        '''INR simulated system test.
        This test steps through the INR process to the point of
        getting a result on screen.
        
        The Test requires an instrumented device and strip.
        
        The strip detect sample detect and fluid detect points are controlled
        via the Pi breakout, the Strip used has a scanned image of the strip
        for edge detect and a barcode for the read.
        
        The UI is driven via the console touch command.
        
        This test could be read as::
            Given the UUT is ready to measure INR
            When a sample is applied
            When the door is closed
            When the fluid detects are triggered
            When a suitable illumination profile is given
            Then an appropriate INR result is displayed
            
        INRP-018 - The instrument shall wait until the temperature has been stable at the target temperature for at
        least 5 second before proceeding.

        - Wait for HTR 1 36 to get issued (appears in the log).
        - Wait for XMSG_HTR_STABLE to be appear in log.
        - Make a note of each HTRDBG log message to determine the timestamps.
          after XMSG_HTR_STABLE assert that in the preceding 5 seconds the temperature remains stable.
        '''

        self.logging.info(
            '*** Test Start: INR simulated system test - Verifying INRP 018.')

        self.inr_setup_no_patient_details_get_heater_log(check_heater_stable_inrp_018=True)

        verdict = self.run_inr_sequence_with_ohct(DIGIPOT_VALUES, LOWER_INR_TIMES, WHOLE_BLOOD_FILTER)

        assert verdict, 'INR test failed'

        self.complete_to_end()

        # Now analyse the heater debug logging to extract timing and temperature values;

        lines = list(itertools.chain(*[output.message.split("\n") for output in
                                       self.base_heater.serial_logger_handler.heater_debug_messages]))

        self.logging.info("Length of output: %d" % len(lines))

        self.base_heater.check_temperatures(lines, period_to_be_stable=5., expected_set_point=36.)

        self.logging.info(
            '*** Test Complete: INR simulated system test - Verifying INRP 018.')

    def test_INR_temperature_inr_020(self):
        '''INR simulated system test.
        This test steps through the INR process to the point of
        getting a result on screen.
         
        The Test requires an instrumented device and strip.
         
        The strip detect sample detect and fluid detect points are controlled
        via the Pi breakout, the Strip used has a scanned image of the strip
        for edge detect and a barcode for the read.
         
        The UI is driven via the console touch command.
         
        This test could be read as::
            Given the UUT is ready to measure 
            When a sample is applied
            When the door is closed
            When the fluid detects are triggered
            When a suitable illumination profile is given
            Then an appropriate INR result is displayed
             
        INRP-020 - The instrument shall continue to maintain the temperature at 36 +/- 1 degrees Centigrade until the
        heating of the strip is no longer required (HTR 0)
        .. note:: This test does not validate the actual result it merely
                  registers that a result was returned.
        '''

        self.logging.info(
            '*** Test Start: INR simulated system test - Verifying INR 020.')

        self.inr_setup_no_patient_details_get_heater_log()
        verdict = self.run_inr_sequence_with_ohct_get_heater_log(DIGIPOT_VALUES, LOWER_INR_TIMES, WHOLE_BLOOD_FILTER)

        self.complete_to_end()

        assert verdict, 'INR assay failed.'

        lines = list(itertools.chain(*[output.message.split("\n") for output in
                                       self.base_heater.serial_logger_handler.heater_debug_messages]))

        self.base_heater.check_temperatures(lines, expected_set_point=36.)

        self.logging.info(
            '*** Test Complete: INR simulated system test - Verifying INR 020.')
