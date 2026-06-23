from __future__ import absolute_import
import time

from framework.config.ui_strings import UI_STRINGS
from framework.test.nottest import nottest

from framework.GPIO.gpio_constants import LED_PIN_RANGE
from framework.GPIO.servo_driver import set_OHCT_position
from framework.assay_general.Audit_Log_List import AuditLogList
from framework.assay_general.Audit_Log_Mes_File import AuditLogFile
from framework.assay_general.constants import (ANIM_MIN_WAIT, TEST_SAVE_AND_UPLOAD,
                                               SCRIPT_COMPLETE, DOOR_CLOSE_TIMEOUT, DCLOSE_TOL, PVREL_INDICATOR,
                                               DELAY_INDICATOR, AUDITLOG, MIN_FLUID_MOVEMENT_WAIT)
from framework.immuno.base_test_immuno import BaseTestImmuno, ERROR_IMMUNO_PROCESSING, MINIMAL_PAUSE
from framework.immuno.immuno_constants import (LED_AS_COVID_WHITE_VALUE_0, LED_AS_COVID_WHITE_VALUE_1,
                                               LED_AS_COVID_WHITE_VALUE_3, LED_AS_COVID_WHITE_VALUE_2,
                                               SPSC_COMMAND_ACCEPTED, ERROR, THRESH_CHECK_OK_MESSAGE,
                                               ERROR_THRESH_CHECK_FAILED, FMOV_ALL_BLADDERS_TARGET_THREE,
                                               FLUID_MOVEMENT_WAIT, FLUID_POSITION_3,
                                               FMOV_ALL_BLADDERS_TARGET_TWO,
                                               FMOV_ALL_BLADDERS_TARGET_FOUR, FLUID_POSITION_4,
                                               FLUID_POSITION_2, RESULT_CHECK_OK_MESSAGE, QOS_COMMAND,
                                               ASSAY_NR_2, ASSAY_NR_3, ASSAY_NR_4,
                                               ERROR_TEST_CONTROL_FAIL, QC_LEVEL_2_LOT_NUMBER_NT_PROBNP_SCHEME1,
                                               QC_LEVEL_2_LOT_NUMBER_NT_PROBNP_SCHEME2)


class BaseTestNTproBNP(BaseTestImmuno):

    @classmethod
    def setup_class(cls, nfc_tag='valid_ntprobnp_tag_1000243.txt', nfc_fail_hard=False, **kwargs):
        cls.generate_lcf_bin_files(file_path='ntprobnp_binaries/Master_NTproBNP_1000243.lct')
        super(BaseTestNTproBNP, cls).setup_class(nfc_tag=nfc_tag, nfc_fail_hard=nfc_fail_hard, assay='NTproBNP')

    def _turn_on_NTproBNP_sample_LEDs(self, value_0=LED_AS_COVID_WHITE_VALUE_0, value_1=LED_AS_COVID_WHITE_VALUE_1,
                                      value_2=LED_AS_COVID_WHITE_VALUE_2, value_3=LED_AS_COVID_WHITE_VALUE_3):
        # LEDs for channels 1, 2 and 3 as channel 0 is control solution.
        LED_VARYING_INTENSITY = [value_3, value_2, value_1, value_0]
        for idx, led in enumerate(LED_PIN_RANGE):
            self.strip.write_pot(led, LED_VARYING_INTENSITY[idx])

    @nottest
    def _select_test_sample_type_NTproBNP(self, sample='Plasma'):
        self.wait_for_serial_output(UI_STRINGS.SELECT_SAMPLE_TYPE_SCREEN, test_step=True)
        if sample == 'Plasma':
            self.touch_ui_object(self.po.popups.select_plasma_ddimer)
        elif sample == 'Capillary':
            self.touch_ui_object(self.po.popups.select_capillary_ddimer)
        elif sample == 'Venous':
            self.touch_ui_object(self.po.popups.select_venous_ddimer)

        self.sleep(ANIM_MIN_WAIT)
        self.touch_ui_object(self.po.popups.confirm_button)

    def _simulate_fluid_return_for_all_channels(self, wait_for='RSP:{TYPE:FWAIT'):

        self._clear_fluid_in_all_channels_to_position(FLUID_POSITION_4)

        self.sleep(MINIMAL_PAUSE)

        self._clear_fluid_in_all_channels_to_position(FLUID_POSITION_3)

        self.sleep(MINIMAL_PAUSE)

        self._clear_fluid_in_all_channels_to_position(FLUID_POSITION_2)

        self.wait_for_serial_output(wait_for_value=wait_for,
                                    timeout=120,
                                    test_step=True)

    def self_check_before_NTproBNP(self):
        # wait for heating complete
        self._wait_for_heating_complete()

        self._simulate_bladder_movements()

        self._wait_for_head_homed_ack()

        self.wait_for_serial_output(SPSC_COMMAND_ACCEPTED,
                                    timeout=240,
                                    error_condition=ERROR)

        self.wait_for_serial_output(THRESH_CHECK_OK_MESSAGE,
                                    test_step=False,
                                    timeout=60,
                                    error_condition=ERROR_THRESH_CHECK_FAILED)

        self._wait_for_add_sample_indication()

    def run_NTproBNP_sequence(self, result_invalid=False, test_control_fail=False):

        self._simulate_fluid_mov_in_all_channels_to_target_a()

        self._simulate_fluid_mov_in_all_channels_to_target_b()

        self.wait_for_serial_output(wait_for_value="DELAY 120000;",
                                    timeout=300,
                                    test_step=True)

        self._simulate_fluid_mov_in_all_channels_to_target_c()

        self._turn_on_NTproBNP_sample_LEDs()

        self.wait_for_serial_output(SPSC_COMMAND_ACCEPTED,
                                    timeout=240,
                                    error_condition=ERROR)

        self.wait_for_serial_output(QOS_COMMAND,
                                    test_step=False,
                                    timeout=60)

        self.wait_for_serial_output(RESULT_CHECK_OK_MESSAGE,
                                    test_step=False,
                                    timeout=60,
                                    error_condition=ERROR_THRESH_CHECK_FAILED)

        self.wait_for_serial_output(PVREL_INDICATOR,
                                    test_step=True,
                                    timeout=150,
                                    error_condition=ERROR)

        self._simulate_fluid_return_for_all_channels(wait_for=DELAY_INDICATOR)

        self.wait_for_serial_output(SPSC_COMMAND_ACCEPTED,
                                    timeout=240,
                                    error_condition=ERROR)

        self.wait_for_serial_output(QOS_COMMAND,
                                    test_step=False,
                                    timeout=60)

        if test_control_fail:
            test_complete = self.wait_for_serial_output(ERROR_TEST_CONTROL_FAIL,
                                                        test_step=False,
                                                        timeout=10)

        elif result_invalid:
            test_complete = self.wait_for_serial_output(wait_for_value=SCRIPT_COMPLETE,
                                                        timeout=90,)

        else:
            self.wait_for_serial_output(SCRIPT_COMPLETE,
                                        timeout=90,
                                        error_condition=ERROR)

            test_complete = self.wait_for_serial_output(wait_for_value=TEST_SAVE_AND_UPLOAD,
                                                        timeout=60,
                                                        test_step=False,
                                                        error_condition=ERROR_IMMUNO_PROCESSING)
        set_OHCT_position(1)
        self._turn_off_sample_leds()

        return test_complete

    def _simulate_fluid_mov_in_all_channels_to_target_a(self):

        self.wait_for_serial_output(
            FMOV_ALL_BLADDERS_TARGET_TWO,
            timeout=50,
            test_step=True)

        # Short delay before sending fluid movement signal
        self.sleep(FLUID_MOVEMENT_WAIT)

        # Simulate movement to target position three - Fluid is at second contact.
        self._move_fluid_in_all_channels_to_position(FLUID_POSITION_2)

        self.wait_for_serial_output(wait_for_value="DELAY 5000;",
                                    timeout=120,
                                    test_step=True)

    def _simulate_fluid_mov_in_all_channels_to_target_b(self):

        self.wait_for_serial_output(
            FMOV_ALL_BLADDERS_TARGET_THREE,
            timeout=120,
            test_step=True)

        self.sleep(5)

        # Simulate movement to target position three - Fluid is at second contact.
        self._move_fluid_in_all_channels_to_position(FLUID_POSITION_3, timeout=80)

        self.wait_for_serial_output(wait_for_value="DELAY 5000;",
                                    timeout=120,
                                    test_step=True)

    def _simulate_fluid_mov_in_all_channels_to_target_c(self):

        self.wait_for_serial_output(
            FMOV_ALL_BLADDERS_TARGET_FOUR,
            timeout=200,
            test_step=True)

        # Short delay before sending fluid movement signal
        self.sleep(FLUID_MOVEMENT_WAIT)

        # Simulate movement to target position four - Fluid is at third contact.
        self._move_fluid_in_all_channels_to_position(FLUID_POSITION_4)

    def _simulate_fluid_mov_too_fast_in_channels_to_target_B(self):
        self.wait_for_serial_output(
            FMOV_ALL_BLADDERS_TARGET_THREE,
            timeout=30,
            test_step=True)

        self.sleep(MIN_FLUID_MOVEMENT_WAIT)

        # Simulate movement to target position three - Fluid is at second contact.
        self._move_fluid_in_all_channels_to_position(FLUID_POSITION_3)

    def _simulate_fluid_mov_too_fast_in_channels_to_target_C(self):
        self.wait_for_serial_output(
            FMOV_ALL_BLADDERS_TARGET_FOUR,
            timeout=300,
            test_step=True)

        self.sleep(MIN_FLUID_MOVEMENT_WAIT)

        # Simulate movement to target position three - Fluid is at second contact.
        self._move_fluid_in_all_channels_to_position(FLUID_POSITION_4)

    def NTproBNP_setup_with_patient_details(self,
                                            log_in=True,
                                            home_screen=True,
                                            scan_lot_file=True,
                                            patient_id=None,
                                            first_name=None,
                                            last_name=None,
                                            sample='Plasma',
                                            skip_door_close=False,
                                            ohct_filter=1,
                                            expect_hct_fail=False):

        self.logging.info(sample)

        is_within_timeout_tolerance, time_stamps = self.NTproBNP_setup_with_patient_details_no_fluid_move(
            log_in=log_in,
            home_screen=home_screen,
            scan_lot_file=scan_lot_file,
            patient_id=patient_id,
            first_name=first_name,
            last_name=last_name,
            sample=sample,
            skip_door_close=skip_door_close)

        if not skip_door_close:
            # If we're skipping door close we won't even get this far.
            self._perform_wet_ohct_measurements(ohct_filter)

            if not expect_hct_fail:
                self.wait_for_serial_output(wait_for_value="DELAY 2000;",
                                            timeout=120,
                                            test_step=True)

        return is_within_timeout_tolerance, time_stamps

    def NTproBNP_setup_with_patient_details_no_fluid_move(self,
                                                          log_in=True,
                                                          home_screen=True,
                                                          scan_lot_file=True,
                                                          patient_id=None,
                                                          first_name=None,
                                                          last_name=None,
                                                          sample='Plasma',
                                                          skip_door_close=False):

        self.NTproBNP_setup_with_patient_user_setup(log_in, home_screen, scan_lot_file,
                                                    patient_id, first_name, last_name, sample)

        time_before_strip_prep = time.time()

        self.self_check_before_NTproBNP()

        time_before_add_sample = time.time()

        self._add_sample_immuno()

        is_within_timeout_tolerance = False

        if skip_door_close:

            time_difference = self.get_response_time_for_dclose_timeout()

            self.logging.info('Timeout is: {}'.format(time_difference))

            # The Instrument shall abort the test if door closure is not detected within 13 second.
            if DOOR_CLOSE_TIMEOUT - DCLOSE_TOL < float(time_difference) < DOOR_CLOSE_TIMEOUT + DCLOSE_TOL:
                is_within_timeout_tolerance = True
        else:
            self._close_the_door()

        return is_within_timeout_tolerance, [time_before_strip_prep, time_before_add_sample]

    def NTproBNP_setup_with_patient_user_setup(self,
                                               log_in=True,
                                               home_screen=True,
                                               scan_lot_file=True,
                                               patient_id=None,
                                               first_name=None,
                                               last_name=None,
                                               sample='Plasma'):

        if log_in:
            self.do_login_user()

        if home_screen:
            self._select_patient_test_from_home_screen()

        self._add_patient_details(patient_id, first_name, last_name)

        self._open_door_and_insert_strip(scan_lot_file=scan_lot_file)

        if sample is not None:
            self._select_test_sample_type_NTproBNP(sample)

    def qc_setup_NTproBNP_scheme1(self,
                                  log_in=True,
                                  home_screen=True,
                                  scan_lot_file=True,
                                  lot_number=QC_LEVEL_2_LOT_NUMBER_NT_PROBNP_SCHEME1,
                                  ohct_filter=1,
                                  expect_hct_fail=False):

        self.qc_setup_no_fluid_move_NTproBNP(log_in=log_in,
                                             home_screen=home_screen,
                                             scan_lot_file=scan_lot_file,
                                             lot_number=lot_number)

        self._perform_wet_ohct_measurements(ohct_filter)

        if not expect_hct_fail:
            self.wait_for_serial_output(wait_for_value="DELAY 2000;",
                                        timeout=120,
                                        test_step=True)

    def qc_setup_NTproBNP_scheme2(self,
                                  log_in=True,
                                  home_screen=True,
                                  scan_lot_file=True,
                                  lot_number=QC_LEVEL_2_LOT_NUMBER_NT_PROBNP_SCHEME2,
                                  ohct_filter=1,
                                  expect_hct_fail=False):

        self.qc_setup_no_fluid_move_NTproBNP(log_in=log_in,
                                             home_screen=home_screen,
                                             scan_lot_file=scan_lot_file,
                                             lot_number=lot_number)

        self._perform_wet_ohct_measurements(ohct_filter)

        if not expect_hct_fail:
            self.wait_for_serial_output(wait_for_value="DELAY 2000;",
                                        timeout=120,
                                        test_step=True)

    def qc_setup_no_fluid_move_NTproBNP(self, log_in, home_screen, scan_lot_file, lot_number):

        if log_in:
            self.do_login_user()

        if home_screen:
            self._select_qc_test_from_home_screen()

        self._open_door_and_insert_strip(scan_lot_file=scan_lot_file)

        self._turn_on_leds()

        self._select_qc_level_and_qc_lot_number(lot_number=lot_number)

        # wait for heating complete
        self._wait_for_heating_complete()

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

        self._add_sample_immuno()

        self._close_the_door()

    def run_NTproBNP_sequence_and_get_optical_values(self, before_result_check=False):

        output = ""

        self._simulate_fluid_mov_in_all_channels_to_target_a()

        self._simulate_fluid_mov_in_all_channels_to_target_b()

        self.wait_for_serial_output(wait_for_value="DELAY 120000;",
                                    timeout=300,
                                    test_step=True)

        self._simulate_fluid_mov_in_all_channels_to_target_c()

        self._turn_on_NTproBNP_sample_LEDs()

        self.wait_for_serial_output(SPSC_COMMAND_ACCEPTED,
                                    timeout=240,
                                    error_condition=ERROR)

        self.wait_for_serial_output(QOS_COMMAND,
                                    test_step=False,
                                    timeout=60)

        output = self.wait_for_serial_output(RESULT_CHECK_OK_MESSAGE,
                                             test_step=False,
                                             timeout=60,
                                             error_condition=ERROR_THRESH_CHECK_FAILED)

        self.wait_for_serial_output(PVREL_INDICATOR,
                                    test_step=True,
                                    timeout=150,
                                    error_condition=ERROR)

        self._simulate_fluid_return_for_all_channels(wait_for=DELAY_INDICATOR)

        self.wait_for_serial_output(SPSC_COMMAND_ACCEPTED,
                                    timeout=240,
                                    error_condition=ERROR)

        self.wait_for_serial_output(QOS_COMMAND,
                                    test_step=False,
                                    timeout=60)

        if before_result_check:
            self.wait_for_serial_output(SCRIPT_COMPLETE,
                                        timeout=30,
                                        test_step=True)
            if not output:
                return False, []
        else:
            output = self.wait_for_serial_output(SCRIPT_COMPLETE,
                                                 timeout=30,
                                                 test_step=True)

        optical_signal_params = self._get_optical_signal_params(output)

        test_complete = self.wait_for_serial_output(TEST_SAVE_AND_UPLOAD,
                                                    timeout=60,
                                                    test_step=True,
                                                    error_condition=ERROR_IMMUNO_PROCESSING)

        set_OHCT_position(1)
        self._turn_off_sample_leds()

        return test_complete, optical_signal_params

    def get_calibrated_NTproBNP_assay_values(self):
        """ Get list of auditlog files and use the latest one.
            :return: calibrated assay values
        """

        auditlog_list = AuditLogList().get_list_of_results()
        auditlog_list.sort(reverse=True)
        latest_auditlog = auditlog_list[0]

        mes_file = AuditLogFile(AUDITLOG, latest_auditlog)

        assay_params_2 = self._get_assay_calibration_values(mes_file, ASSAY_NR_2)
        assay_params_3 = self._get_assay_calibration_values(mes_file, ASSAY_NR_3)
        assay_params_4 = self._get_assay_calibration_values(mes_file, ASSAY_NR_4)

        cal_value_assay_2 = self._return_calculated_assay_calibration(assay_params_2, ASSAY_NR_2)
        cal_value_assay_3 = self._return_calculated_assay_calibration(assay_params_3, ASSAY_NR_3)
        cal_value_assay_4 = self._return_calculated_assay_calibration(assay_params_4, ASSAY_NR_4)

        return [cal_value_assay_2, cal_value_assay_3, cal_value_assay_4]

    def calculate_average_of_high_signals(self, calibrated_signals):

        calibrated_signal_list = [calibrated_signals[0], calibrated_signals[1]]

        average_of_assay = sum(calibrated_signal_list) / len(calibrated_signal_list)

        return average_of_assay, calibrated_signal_list
