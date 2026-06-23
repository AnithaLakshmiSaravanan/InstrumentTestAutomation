from __future__ import absolute_import
from time import time

from framework.config.ui_strings import UI_STRINGS
from framework.test.nottest import nottest

from framework.GPIO.servo_driver import set_OHCT_position
from framework.assay_general.constants import (ANIM_MIN_WAIT, PVREL_INDICATOR,
                                               SCRIPT_COMPLETE, TEST_SAVE_AND_UPLOAD, DELAY_INDICATOR,
                                               SAMPLE_DETECTED_ACK, DOOR_CLOSE_TIMEOUT, DCLOSE_TOL)
from framework.immuno.base_test_covid_antigen_ultra import BaseTestCovidAntiUltra
from framework.immuno.base_test_immuno import ERROR_IMMUNO_PROCESSING
from framework.immuno.immuno_constants import (FLUID_POSITION_3, FMOV_BLADDER_EIGHT_TARGET_THREE,
                                               SPSC_COMMAND_ACCEPTED, ERROR,
                                               FLUID_POSITION_4, FMOV_BLADDER_EIGHT_TARGET_FOUR,
                                               QOS_COMMAND, AOS_COMMAND, SPST_COMMAND_STATUS_OK,
                                               ERROR_TEST_CONTROL_FAIL, FLUID_MOVEMENT_WAIT_ULTRA,
                                               QC_LEVEL_2_LOT_NUMBER_COVID_AG_ULTRA,
                                               FMOV_BLADDER_EIGHT_TARGET_TWO, FLUID_POSITION_2)
from framework.test.test import BaseTestCase


MINIMAL_PAUSE = 1.5


class BaseTestCovidAntiUltraPooled(BaseTestCovidAntiUltra):


    @classmethod
    def setup_class(cls, nfc_tag='valid_covid_anti_ultra_pooled_tag_1000243.txt', nfc_fail_hard=False,
                    assay='covid_anti_ultra_pooled'):
        cls.generate_lcf_bin_files(file_path="covid_ultra_pooled_binaries/Master_Covid_Ultra_Pooled_1000243.lct")
        super(BaseTestCovidAntiUltraPooled, cls).setup_class(nfc_tag=nfc_tag, nfc_fail_hard=nfc_fail_hard,
                                                             assay=assay)

    @nottest
    def _select_test_sample_type_covid_antigen_ultra(self, sample='Nasal'):
        self.wait_for_serial_output(UI_STRINGS.SELECT_SAMPLE_TYPE_SCREEN, test_step=True)
        if sample == 'Nasal':
            self.touch_ui_object(self.po.popups.select_nasal_covid_anti_ultra)
        else:
            message = "Incorrect sample type passed: '{}'".format(sample)
            self.logging.error(message)
            raise ValueError(message)

        self.sleep(ANIM_MIN_WAIT)
        self.touch_ui_object(self.po.popups.confirm_button)

    def covid_antigen_ultra_pooled_setup_with_patient_user_setup(self,
                                                                 log_in=True,
                                                                 scan_lot_file=True,
                                                                 num_of_patients_to_add=2,
                                                                 patient_table=[],
                                                                 sample='Nasal',
                                                                 enable_pooled_test=True):
        if not patient_table:
            for x in range(1, num_of_patients_to_add + 1):
                patient_table.append({
                    "patient_id": "PID {}".format(x),
                    "first_name": "F Name {}".format(x),
                    "last_name": "L Name {}".format(x)
                })

        if log_in:
            self.do_login_admin()

        if enable_pooled_test:
            self._enable_pooled_test_in_settings()

        self._select_pooled_test_from_home_screen()

        self._add_pooled_patients_details(patient_table=patient_table)

        self._open_door_and_insert_strip(scan_lot_file=scan_lot_file)

        self._turn_on_leds()

        self._select_test_sample_type_covid_antigen_ultra(sample=sample)

    def run_covid_antigen_ultra_pooled_sequence(self, test_control_fail=False):

        self._simulate_fluid_mov_in_channel_to_position_ultra(channel=4,
                                                              target_position=FLUID_POSITION_3,
                                                              wait_for_value=FMOV_BLADDER_EIGHT_TARGET_THREE)

        self.wait_for_serial_output(SPSC_COMMAND_ACCEPTED,
                                    timeout=240,
                                    error_condition=ERROR,
                                    test_step=True)

        self.wait_for_serial_output("DELAY 10000",
                                    timeout=240,
                                    error_condition=ERROR,
                                    test_step=True)

        self._simulate_fluid_mov_in_channel_to_position_ultra(channel=4,
                                                              target_position=FLUID_POSITION_4,
                                                              wait_for_value=FMOV_BLADDER_EIGHT_TARGET_FOUR)

        self.wait_for_serial_output("DELAY 10000",
                                    timeout=240,
                                    error_condition=ERROR,
                                    test_step=True)

        self.wait_for_serial_output(SPSC_COMMAND_ACCEPTED,
                                    timeout=240,
                                    error_condition=ERROR,
                                    test_step=True)

        self.wait_for_serial_output(QOS_COMMAND,
                                    test_step=False,
                                    timeout=60)

        self.wait_for_serial_output(AOS_COMMAND,
                                    test_step=False,
                                    timeout=30)

        self.wait_for_serial_output(PVREL_INDICATOR,
                                    timeout=120,
                                    error_condition=ERROR)

        self._simulate_fluid_return_for_all_channels_ultra()

        self.wait_for_serial_output(SPSC_COMMAND_ACCEPTED,
                                    timeout=240,
                                    error_condition=ERROR,
                                    test_step=True)

        self.wait_for_serial_output(QOS_COMMAND,
                                    test_step=False,
                                    timeout=60)

        self.wait_for_serial_output(SPST_COMMAND_STATUS_OK,
                                    test_step=False,
                                    timeout=60)

        self.wait_for_serial_output(SCRIPT_COMPLETE,
                                    timeout=90,
                                    error_condition=ERROR)

        if test_control_fail:
            result = self.wait_for_serial_output(ERROR_TEST_CONTROL_FAIL,
                                                 test_step=False,
                                                 timeout=10)
            return result
        else:
            test_complete = self.wait_for_serial_output(TEST_SAVE_AND_UPLOAD,
                                                        timeout=60,
                                                        test_step=True,
                                                        error_condition=ERROR_IMMUNO_PROCESSING)

        set_OHCT_position(1)
        self._turn_off_sample_leds()

        return test_complete

    def _simulate_fluid_mov_in_channel_to_position_ultra(self, channel, target_position, wait_for_value):

        self.wait_for_serial_output(
            wait_for_value=wait_for_value,
            timeout=30,
            test_step=True)

        # Short delay before sending fluid movement signal
        self.sleep(FLUID_MOVEMENT_WAIT_ULTRA)

        # Simulate movement to target position for given channel.
        self._move_fluid_in_channels_to_position(channel=channel, target_position=target_position)

    def qc_setup_covid_antigen_ultra_pooled_no_fluid_move(self,
                                                          log_in=True,
                                                          home_screen=True,
                                                          scan_lot_file=True,
                                                          lot_number=QC_LEVEL_2_LOT_NUMBER_COVID_AG_ULTRA):

        self.qc_setup_covid_antigen_ultra_pooled(log_in=log_in,
                                                 home_screen=home_screen,
                                                 scan_lot_file=scan_lot_file,
                                                 lot_number=lot_number)

    def qc_setup_covid_antigen_ultra_pooled(self,
                                            log_in=True,
                                            home_screen=True,
                                            scan_lot_file=True,
                                            lot_number=QC_LEVEL_2_LOT_NUMBER_COVID_AG_ULTRA):

        if log_in:
            self.do_login_user()

        if home_screen:
            self._select_qc_test_from_home_screen()

        self._open_door_and_insert_strip(scan_lot_file=scan_lot_file)

        self._turn_off_leds()

        self._select_qc_level_and_qc_lot_number(lot_number=lot_number)

        self.simulate_strip_movements_until_log_event(wait_for_value=DELAY_INDICATOR,
                                                      wait_timeout_secs=90)

        self.simulate_strip_movements_until_log_event(wait_for_value=DELAY_INDICATOR,
                                                      wait_timeout_secs=90)

        self._wait_for_heating_complete()

        self._turn_off_leds()

        self._wait_for_add_sample_indication()

        self._add_sample_immuno(wait_for_value=SAMPLE_DETECTED_ACK)

        self._simulate_fluid_mov_in_channel_to_position_ultra(channel=4,
                                                              target_position=FLUID_POSITION_2,
                                                              wait_for_value=FMOV_BLADDER_EIGHT_TARGET_TWO)

        self._close_the_door()

    def get_list_of_expected_displayed_result_assays(self):

        NOT_DISPLAYED = 0
        DISPLAYED = 1

        # Result indexes for each assay
        SARS_COV_2_Ag_RESULT_IDX = 1
        CONTROL_RESULT = 2

        return [DISPLAYED * SARS_COV_2_Ag_RESULT_IDX,
                NOT_DISPLAYED * CONTROL_RESULT]

    def _simulate_fluid_return_for_all_channels_ultra(self):

        self._clear_fluid_in_all_channels_to_position(FLUID_POSITION_4)

        self.sleep(MINIMAL_PAUSE)

        self._clear_fluid_in_all_channels_to_position(FLUID_POSITION_3)

        self.sleep(MINIMAL_PAUSE)

        self._clear_fluid_in_all_channels_to_position(FLUID_POSITION_2)

    def self_check_before_covid_antigen_ultra_pooled(self):

        self.simulate_strip_movements_until_log_event(wait_for_value=DELAY_INDICATOR,
                                                      wait_timeout_secs=90)

        self.simulate_strip_movements_until_log_event(wait_for_value=DELAY_INDICATOR,
                                                      wait_timeout_secs=90)

        self._wait_for_heating_complete()

        self._turn_off_leds()

        self._wait_for_add_sample_indication()

    def covid_antigen_ultra_pooled_setup_with_patient_details(self,
                                                              log_in=True,
                                                              scan_lot_file=True,
                                                              sample='Nasal',
                                                              skip_door_close=False):

        self.logging.info(sample)

        self.covid_antigen_ultra_pooled_setup_with_patient_user_setup(log_in=log_in,
                                                                      scan_lot_file=scan_lot_file,
                                                                      num_of_patients_to_add=2,
                                                                      patient_table=[],
                                                                      sample='Nasal',
                                                                      enable_pooled_test=True)

        self.self_check_before_covid_antigen_ultra_pooled()

        self._add_sample_immuno(SAMPLE_DETECTED_ACK)

        self._simulate_fluid_mov_in_channel_to_position_ultra(channel=4,
                                                              target_position=FLUID_POSITION_2,
                                                              wait_for_value=FMOV_BLADDER_EIGHT_TARGET_TWO)

        is_within_timeout_tolerance = False

        if skip_door_close:

            time_difference = self.get_response_time_for_dclose_timeout()

            self.logging.info('Timeout is: {}'.format(time_difference))

            if DOOR_CLOSE_TIMEOUT - DCLOSE_TOL < float(time_difference) < DOOR_CLOSE_TIMEOUT + DCLOSE_TOL:
                is_within_timeout_tolerance = True
        else:
            self._close_the_door()

        return is_within_timeout_tolerance

    def run_covid_antigen_ultra_pooled_sequence_and_get_optical_values(self,
                                                                       before_AOS=False,
                                                                       test_control_fail=False):

        self._simulate_fluid_mov_in_channel_to_position_ultra(channel=4,
                                                              target_position=FLUID_POSITION_3,
                                                              wait_for_value=FMOV_BLADDER_EIGHT_TARGET_THREE)

        self.wait_for_serial_output(SPSC_COMMAND_ACCEPTED,
                                    timeout=240,
                                    error_condition=ERROR,
                                    test_step=True)

        self.wait_for_serial_output("DELAY 10000",
                                    timeout=240,
                                    error_condition=ERROR,
                                    test_step=True)

        self._simulate_fluid_mov_in_channel_to_position_ultra(channel=4,
                                                              target_position=FLUID_POSITION_4,
                                                              wait_for_value=FMOV_BLADDER_EIGHT_TARGET_FOUR)

        self.wait_for_serial_output("DELAY 10000",
                                    timeout=240,
                                    error_condition=ERROR,
                                    test_step=True)

        self.wait_for_serial_output(SPSC_COMMAND_ACCEPTED,
                                    timeout=240,
                                    error_condition=ERROR,
                                    test_step=True)

        self.wait_for_serial_output(QOS_COMMAND,
                                    test_step=False,
                                    timeout=60)

        output = self.wait_for_serial_output(AOS_COMMAND, test_step=False, timeout=30)

        output_AOS_ch1 = self.wait_for_serial_output("AOS 3 1 1 30;")

        BaseTestCase.last_serial_data = None

        output_AOS_ch2 = self.wait_for_serial_output("RSP:{TYPE:AOS, STATUS:OK_STATUS")

        self.wait_for_serial_output(PVREL_INDICATOR,
                                    timeout=120,
                                    error_condition=ERROR)

        self._simulate_fluid_return_for_all_channels_ultra()

        self.wait_for_serial_output(SPSC_COMMAND_ACCEPTED,
                                    timeout=240,
                                    error_condition=ERROR,
                                    test_step=True)

        self.wait_for_serial_output(QOS_COMMAND,
                                    test_step=False,
                                    timeout=60)

        if before_AOS:

            self.wait_for_serial_output(SPST_COMMAND_STATUS_OK,
                                        test_step=False,
                                        timeout=60)

            if not output:
                return False, []
        else:
            output = self.wait_for_serial_output('CHANNEL_SUBTRACTION',
                                                 timeout=30,
                                                 test_step=True)

            self.wait_for_serial_output(SPST_COMMAND_STATUS_OK,
                                        test_step=False,
                                        timeout=60)

        self.wait_for_serial_output(SCRIPT_COMPLETE,
                                    timeout=30,
                                    test_step=True)

        optical_signal_params = self._get_optical_signal_params(output)

        if test_control_fail:
            result = self.wait_for_serial_output(ERROR_TEST_CONTROL_FAIL,
                                                 test_step=False,
                                                 timeout=10)
            return result
        else:
            test_complete = self.wait_for_serial_output(TEST_SAVE_AND_UPLOAD,
                                                        timeout=60,
                                                        test_step=True,
                                                        error_condition=ERROR_IMMUNO_PROCESSING)

        set_OHCT_position(1)
        self._turn_off_sample_leds()

        return test_complete, optical_signal_params, output_AOS_ch1, output_AOS_ch2, output

    def covid_antigen_ultra_pooled_setup_with_patient_details_run_time(self, skip_door_close=False):

        time_stamps = self.covid_antigen_ultra_pooled_setup_with_patient_details_no_fluid_move()

        self._simulate_fluid_mov_in_channel_to_position_ultra(channel=4,
                                                              target_position=FLUID_POSITION_2,
                                                              wait_for_value=FMOV_BLADDER_EIGHT_TARGET_TWO)

        is_within_timeout_tolerance = False

        if skip_door_close:

            time_difference = self.get_response_time_for_dclose_timeout()

            self.logging.info('Timeout is: {}'.format(time_difference))

            if DOOR_CLOSE_TIMEOUT - DCLOSE_TOL < float(time_difference) < DOOR_CLOSE_TIMEOUT + DCLOSE_TOL:
                is_within_timeout_tolerance = True
        else:
            self._close_the_door()

        return is_within_timeout_tolerance, time_stamps

    def covid_antigen_ultra_pooled_setup_with_patient_details_no_fluid_move(self,
                                                                            log_in=True,
                                                                            scan_lot_file=True):

        self.covid_antigen_ultra_pooled_setup_with_patient_user_setup(log_in,
                                                                      scan_lot_file,
                                                                      patient_table=[],
                                                                      sample='Nasal',
                                                                      enable_pooled_test=True)

        time_before_strip_prep = time()
        self.self_check_before_covid_antigen_ultra()
        time_before_add_sample = time()

        self._add_sample_immuno(wait_for_value=SAMPLE_DETECTED_ACK)

        return [time_before_strip_prep, time_before_add_sample]
