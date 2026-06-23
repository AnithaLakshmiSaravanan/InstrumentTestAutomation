from __future__ import absolute_import
import re
from time import time
from framework.assay_general.constants import (DELAY_REL_INDICATOR, FMOV_BLADDER_ONE_TARGET_TWO,
                                               FMOV_BLADDER_ONE_TARGET_THREE, FMOV_BLADDER_ONE_TARGET_FOUR,
                                               SEALWAIT_INDICATOR, ERROR_STRIP_SEAL_TIMEOUT, SCRIPT_COMPLETE,
                                               TEST_SAVE_AND_UPLOAD, DCLOSE_TOL,
                                               SAMPLE_DETECTED_ACK, DELAY_INDICATOR)
from framework.immuno.base_test_immuno import ERROR_IMMUNO_PROCESSING
from framework.immuno.immuno_constants import (SSCPARAM_OK_MESSAGE, FLUID_POSITION_2, CHANNEL_1,
                                               FLUID_POSITION_3,
                                               FLUID_POSITION_4, LED_AS_WHITE_VALUE_COVID_ULTRA_0,
                                               LED_AS_WHITE_VALUE_COVID_ULTRA_1, LED_AS_WHITE_VALUE_COVID_ULTRA_2,
                                               LED_AS_WHITE_VALUE_COVID_ULTRA_3)
from framework.molecular.base_test_molecular import BaseTestMolecular
from framework.test.test import BaseTestCase
DOOR_CLOSE_TIMEOUT = 60

class BaseTestStrepA(BaseTestMolecular):

    @classmethod
    def setup_class(cls, nfc_tag='valid_strep_a_tag_1000243.txt', nfc_fail_hard=False, assay='strepA'):
        super(BaseTestStrepA, cls).setup_class(nfc_tag=nfc_tag,
                                               nfc_fail_hard=nfc_fail_hard,
                                               assay=assay)

    def strep_a_setup_with_patient_user_setup(self, log_in=True, home_screen=True, scan_lot_file=True,
                                              patient_id=None, first_name=None, last_name=None,
                                              sample='Throat swab'):
        self._turn_off_leds()

        if log_in:
            self.do_login_user()

        if home_screen:
            self._select_patient_test_from_home_screen()

        self._add_patient_details(patient_id, first_name, last_name)

        self._open_door_and_insert_strip(scan_lot_file=scan_lot_file)

        self._select_test_sample_type_strep_a(sample)

    def self_check_before_strep_a(self):

        self.simulate_strip_movements_until_log_event(wait_for_value=SSCPARAM_OK_MESSAGE,
                                                      wait_timeout_secs=90,
                                                      test_step=True)

        self._wait_for_heating_complete()

        self.wait_for_serial_output(wait_for_value=DELAY_REL_INDICATOR,
                                    timeout=200)

        self._wait_for_add_sample_indication(timeout=240)

    def strep_a_setup_with_patient_details_no_fluid_move(self,
                                                         log_in=True, home_screen=True,
                                                         scan_lot_file=True, patient_id=None,
                                                         first_name=None, last_name=None,
                                                         sample='Throat swab',
                                                         skip_door_close=False):

        self.strep_a_setup_with_patient_user_setup(log_in=log_in, home_screen=home_screen, scan_lot_file=scan_lot_file,
                                                   patient_id=patient_id, first_name=first_name, last_name=last_name,
                                                   sample=sample)

        time_before_strip_prep = time()

        self.self_check_before_strep_a()

        time_before_add_sample = time()

        time_stamps = [time_before_strip_prep, time_before_add_sample]

        self._add_sample_immuno(wait_for_value=SAMPLE_DETECTED_ACK, timeout=240)

        is_within_timeout_tolerance = False

        if skip_door_close:

            time_difference = self.get_response_time_for_dclose_timeout()

            self.logging.info('Timeout is: {}'.format(time_difference))

            if DOOR_CLOSE_TIMEOUT - DCLOSE_TOL < float(time_difference) < DOOR_CLOSE_TIMEOUT + DCLOSE_TOL:
                is_within_timeout_tolerance = True
        else:
            self._close_the_door(wait_for="XMSG_DOOR_CLOSED")

        return is_within_timeout_tolerance, time_stamps

    def _simulate_fliftup_for_strep_a(self):
        self.wait_for_serial_output(wait_for_value="TYPE:FLIFTUP, STATUS:OK_COMMAND_ACCEPTED")
        self._set_and_clear_bladder_down(channels=[1, 2, 3])

    def _simulate_seal_wait_strep_a(self):
        self.wait_for_serial_output(wait_for_value=SEALWAIT_INDICATOR,
                                    timeout=700,
                                    error_condition=ERROR_STRIP_SEAL_TIMEOUT,
                                    test_step=True)

        self.strip.clear_fluid_channel_and_position(1, FLUID_POSITION_4)
        self.strip.clear_fluid_channel_and_position(1, FLUID_POSITION_3)
        self.strip.clear_fluid_channel_and_position(1, FLUID_POSITION_2)

    def get_total_number_of_loops_executed(self, log_output, number_of_loops_to_execute):
        search_pattern = re.compile(r'.*TYPE:LOOP_END,(.*?){LOOP Count: (\d)')
        matches = search_pattern.findall(log_output)
        if number_of_loops_to_execute < 4:
            total_number_of_loops_executed = matches[len(matches)-1][1]
        else:
            total_number_of_loops_executed = len(matches)-1

        self.logging.info("Total Number of loops executed: {}".format(int(total_number_of_loops_executed)))

        return int(total_number_of_loops_executed)

    def run_strep_a_sequence(self, number_of_loops_to_execute=4):

        """
        @param number_of_loops_to_execute: valid values 0-4. If value is 0-3 the code will complete
         the given number of loops and will break on the following loop at the second THRESH_BREAK.
          If value is 4 the code will complete the given number of loops and breaks at the end of that loop.
        @return: test_complete status (test result saved) and total number of loops executed.
        """

        self._simulate_fliftup_for_strep_a()

        self._simulate_fluid_mov_in_channel_to_position(channel=CHANNEL_1,
                                                        target_position=FLUID_POSITION_2,
                                                        wait_for_value=FMOV_BLADDER_ONE_TARGET_TWO)

        self._simulate_fluid_mov_in_channel_to_position(channel=CHANNEL_1,
                                                        target_position=FLUID_POSITION_3,
                                                        wait_for_value=FMOV_BLADDER_ONE_TARGET_THREE)

        self._simulate_fluid_mov_in_channel_to_position(channel=CHANNEL_1,
                                                        target_position=FLUID_POSITION_4,
                                                        wait_for_value=FMOV_BLADDER_ONE_TARGET_FOUR)

        self.strip.clear_fluid_channel_and_position(1, FLUID_POSITION_4)

        self._simulate_fluid_mov_in_channel_to_position(channel=CHANNEL_1,
                                                        target_position=FLUID_POSITION_4,
                                                        wait_for_value=FMOV_BLADDER_ONE_TARGET_FOUR)

        self.wait_for_serial_output(wait_for_value="DELAY 15000",
                                    timeout=600)

        self.strip.clear_fluid_channel_and_position(1, FLUID_POSITION_4)

        self._simulate_fluid_mov_in_channel_to_position(channel=CHANNEL_1,
                                                        target_position=FLUID_POSITION_4,
                                                        wait_for_value=FMOV_BLADDER_ONE_TARGET_FOUR)
        self._wait_for_heating_complete()

        self._simulate_seal_wait_strep_a()

        BaseTestCase.last_serial_data = None

        self._wait_for_heating_complete()

        self.wait_for_serial_output(wait_for_value=DELAY_INDICATOR,
                                    timeout=60)

        if 0 <= number_of_loops_to_execute <= 3:
            if number_of_loops_to_execute > 0:

                self.wait_for_serial_output(wait_for_value="LOOP_BREAK C LT 1",
                                            timeout=240)

                self.wait_for_serial_output(wait_for_value="LOG: ScriptRunner Action: LOOP COMPLETE",
                                            timeout=20)

                BaseTestCase.last_serial_data = None

                wait_value = ("TYPE:LOOP_END, STATUS:OK_COMMAND_ACCEPTED, PAYLOAD:{}LOOP Count: {}"
                              .format("{", number_of_loops_to_execute - 1))
            else:
                wait_value = "{TYPE:SPSC, STATUS:OK_COMMAND_ACCEPTED"

            if self.wait_for_serial_output(wait_for_value=wait_value,
                                           timeout=600):
                self._turn_on_sample_leds(value_0=LED_AS_WHITE_VALUE_COVID_ULTRA_0 * 2,
                                          value_1=LED_AS_WHITE_VALUE_COVID_ULTRA_1 * 2,
                                          value_2=LED_AS_WHITE_VALUE_COVID_ULTRA_2 * 2,
                                          value_3=LED_AS_WHITE_VALUE_COVID_ULTRA_3 * 2)
        else:
            self._turn_on_sample_leds(value_0=LED_AS_WHITE_VALUE_COVID_ULTRA_0,
                                      value_1=LED_AS_WHITE_VALUE_COVID_ULTRA_1,
                                      value_2=LED_AS_WHITE_VALUE_COVID_ULTRA_2,
                                      value_3=LED_AS_WHITE_VALUE_COVID_ULTRA_3)

        loop_output = self.wait_for_serial_output(SCRIPT_COMPLETE,
                                                  timeout=800,
                                                  test_step=True)

        test_complete = self.wait_for_serial_output(TEST_SAVE_AND_UPLOAD,
                                                    timeout=60,
                                                    test_step=True,
                                                    error_condition=ERROR_IMMUNO_PROCESSING)

        self._turn_off_sample_leds()

        total_number_of_loops_executed = self.get_total_number_of_loops_executed(loop_output,
                                                                                 number_of_loops_to_execute)

        return test_complete, total_number_of_loops_executed

    def strep_a_qc_set_up_with_no_fluid_move(self, lot_number, log_in=True, home_screen=True, scan_lot_file=True):

        if log_in:
            self.do_login_user()

        if home_screen:
            self._select_qc_test_from_home_screen()

        self._open_door_and_insert_strip(scan_lot_file=scan_lot_file)

        self._turn_on_leds()

        self._select_qc_level_and_qc_lot_number(lot_number=lot_number)

        self.self_check_before_strep_a()

        self._add_sample_immuno(wait_for_value=SAMPLE_DETECTED_ACK, timeout=240)

        self._close_the_door(wait_for="XMSG_DOOR_CLOSED")
