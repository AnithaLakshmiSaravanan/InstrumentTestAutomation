'''
Basic class to incorporate methods needed for the new assay tests.
Focusing on Immuno Assay - Covid Serology (this is also known as Covid Antibody or Ab for short)
Ref: 8256 0596 Embedded Application APIs
Ref: S-RD-DOUT-00128 Immunoassay Workflow Definition Document
Ref: S-RD-DOUT-00230 SARS-CoV-2 IgGIgM Assay Proc Spec
Created on 16th of April 2020
'''
from __future__ import absolute_import

from time import time

from framework.GPIO.gpio_constants import LED_PIN_RANGE
from framework.GPIO.servo_driver import set_OHCT_position
from framework.assay_general.Audit_Log_List import AuditLogList
from framework.assay_general.Audit_Log_Mes_File import AuditLogFile
from framework.assay_general.Lot_File import LotFileFromDevice
from framework.assay_general.TR_File import TestResultFile
from framework.assay_general.TR_List import TestResultList
from framework.assay_general.constants import (TEST_SAVE_AND_UPLOAD, LOT_FILE, SCRIPT_COMPLETE, ERROR_INVALID_SAMPLE,
                                               AUDITLOG, ANIM_MIN_WAIT, DOOR_CLOSE_TIMEOUT,
                                               DCLOSE_TOL, PVREL_INDICATOR, SCRIPT_RUNNER_ERROR)
from framework.config.ui_strings import UI_STRINGS
from framework.immuno.base_test_immuno import BaseTestImmuno
from framework.immuno.immuno_constants import (FMIX_COMMAND_INDICATOR, SPSC_COMMAND_ACCEPTED, FLUID_MOVEMENT_WAIT,
                                               ERROR_LOTFILE_CAL_CURVE_OUT_OF_RANGE,
                                               ERROR_THRESHOLD_RANGE_SENSITIVITY_MAX_DIFF_EXCEEDED,
                                               ERROR_THRESHOLD_HIGH_SENSITIVITY_MAX_DIFF_EXCEEDED,
                                               FLUID_POSITION_2, FLUID_POSITION_3, FLUID_POSITION_4,
                                               FMOV_ALL_BLADDERS_TARGET_TWO,
                                               LED_AS_COVID_WHITE_VALUE_0, LED_AS_COVID_WHITE_VALUE_1,
                                               LED_AS_COVID_WHITE_VALUE_2, LED_AS_COVID_WHITE_VALUE_3,
                                               LED_AS_COVID_LOW_WHITE_VALUE_1, LED_AS_COVID_LOW_WHITE_VALUE_2,
                                               LED_AS_COVID_LOW_WHITE_VALUE_3, FMOV_ALL_BLADDERS_TARGET_THREE,
                                               FMOV_ALL_BLADDERS_TARGET_FOUR, ERROR_THRESHOLD_MAX_DIFF_EXCEEDED,
                                               QC_LEVEL_2_LOT_NUMBER_COVID_AB, ASSAY_NR_2, ASSAY_NR_3, ASSAY_NR_4,
                                               THRESH_CHECK_OK_MESSAGE, ERROR_THRESH_CHECK_FAILED,
                                               QOS_OK_MESSAGE, QOS_COMMAND)
from framework.test.nottest import nottest

ERROR_IMMUNO_PROCESSING = [
    ERROR_LOTFILE_CAL_CURVE_OUT_OF_RANGE,
    ERROR_INVALID_SAMPLE,
    ERROR_THRESHOLD_RANGE_SENSITIVITY_MAX_DIFF_EXCEEDED,
    ERROR_THRESHOLD_HIGH_SENSITIVITY_MAX_DIFF_EXCEEDED,
    ERROR_THRESHOLD_MAX_DIFF_EXCEEDED]

ERROR_QOS_PROCESSING = [
    ERROR_LOTFILE_CAL_CURVE_OUT_OF_RANGE,
    ERROR_INVALID_SAMPLE]

MINIMAL_PAUSE = 1.5


class BaseTestCovidSero(BaseTestImmuno):


    @classmethod
    def setup_class(cls, nfc_tag='valid_covid_sero_tag_1000243.txt', nfc_fail_hard=False, assay='covid_sero'):
        cls.generate_lcf_bin_files(file_path="covid_binaries/covid_sero/Master_Covid_Sero_1000243.lct")
        super(BaseTestCovidSero, cls).setup_class(nfc_tag=nfc_tag, nfc_fail_hard=nfc_fail_hard, assay=assay)

    def _turn_on_covid_sample_leds(self, value_0=LED_AS_COVID_WHITE_VALUE_0, value_1=LED_AS_COVID_WHITE_VALUE_1,
                                   value_2=LED_AS_COVID_WHITE_VALUE_2, value_3=LED_AS_COVID_WHITE_VALUE_3):
        # LEDs for channels 1, 2 and 3 as channel 0 is control solution.
        self._turn_on_sample_leds(value_0=value_0, value_1=value_1, value_2=value_2, value_3=value_3)

    def _turn_on_low_covid_sample_leds(self, value_0=LED_AS_COVID_WHITE_VALUE_0, value_1=LED_AS_COVID_LOW_WHITE_VALUE_1,
                                       value_2=LED_AS_COVID_LOW_WHITE_VALUE_2, value_3=LED_AS_COVID_LOW_WHITE_VALUE_3):
        # LEDs for channels 1, 2 and 3 as channel 0 is control solution.
        self._turn_on_sample_leds(value_0=value_0, value_1=value_1, value_2=value_2, value_3=value_3)

    def _turn_on_varying_intensity_covid_sample_leds(self, led_varying_intensity):
        # LEDs for channels 1, 2 and 3 as channel 0 is control solution.
        led_varying_intensity.reverse()
        for idx, led in enumerate(LED_PIN_RANGE):
            self.strip.write_pot(led, led_varying_intensity[idx])

    @nottest
    def _select_test_sample_type_covid_sero(self, sample='Plasma'):
        self.wait_for_serial_output(UI_STRINGS.SELECT_SAMPLE_TYPE_SCREEN, test_step=True)
        if sample == 'Plasma':
            self.touch_ui_object(self.po.popups.select_plasma_covid_sero)
        elif sample == 'Capillary':
            self.touch_ui_object(self.po.popups.select_capillary_covid_sero)
        elif sample == 'Serum':
            self.touch_ui_object(self.po.popups.select_serum_covid_sero)
        elif sample == 'Venous':
            self.touch_ui_object(self.po.popups.select_venous_covid_sero)

        self.sleep(ANIM_MIN_WAIT)
        self.touch_ui_object(self.po.popups.confirm_button)

    def _clear_fluid_in_three_channels_to_position(self, position):
        self.strip.clear_fluid_channel_and_position(1, position)
        self.strip.clear_fluid_channel_and_position(2, position)
        self.strip.clear_fluid_channel_and_position(3, position)

    def _simulate_fluid_mov_in_all_channels_to_target_a(self):

        self.wait_for_serial_output(
            FMOV_ALL_BLADDERS_TARGET_TWO,
            timeout=240,
            test_step=True)

        # Short delay before sending fluid movement signal
        self.sleep(FLUID_MOVEMENT_WAIT)

        # Simulate movement to target position three - Fluid is at first contact.
        self._move_fluid_in_all_channels_to_position(FLUID_POSITION_2)

        self.wait_for_serial_output(
            FMIX_COMMAND_INDICATOR,
            timeout=120,
            test_step=True)

    def _simulate_fluid_mov_in_all_channels_to_target_b(self):

        self.wait_for_serial_output(
            FMOV_ALL_BLADDERS_TARGET_THREE,
            timeout=240,
            test_step=True)

        # Short delay before sending fluid movement signal
        self.sleep(FLUID_MOVEMENT_WAIT)

        # Simulate movement to target position three - FLuid is at second contact.
        self._move_fluid_in_all_channels_to_position(FLUID_POSITION_3, timeout=30)

        self.wait_for_serial_output(
            FMIX_COMMAND_INDICATOR,
            timeout=120,
            test_step=True)

    def _simulate_fluid_mov_in_all_channels_to_target_c(self):

        self.wait_for_serial_output(
            FMOV_ALL_BLADDERS_TARGET_FOUR,
            timeout=240,
            test_step=True)

        # Short delay before sending fluid movement signal
        self.sleep(FLUID_MOVEMENT_WAIT)

        # Simulate movement to target position four - FLuid is at third contact.
        self._move_fluid_in_all_channels_to_position(FLUID_POSITION_4)

        self.wait_for_serial_output(
            FMIX_COMMAND_INDICATOR,
            timeout=120,
            test_step=True)

    def _simulate_fluid_mov_in_all_channels_to_target_A_and_B(self):

        self.wait_for_serial_output(
            FMOV_ALL_BLADDERS_TARGET_TWO,
            timeout=120,
            test_step=True)

        # Short delay before sending fluid movement signal
        self.sleep(FLUID_MOVEMENT_WAIT)

        # Simulate movement to target position two - Fluid is at first contact.
        self._move_fluid_in_all_channels_to_position(FLUID_POSITION_2)

        self.wait_for_serial_output(
            FMOV_ALL_BLADDERS_TARGET_THREE,
            timeout=30,
            test_step=True)

        # Short delay before sending fluid movement signal
        self.sleep(FLUID_MOVEMENT_WAIT)

        # Simulate movement to target position two - Fluid is at first contact.
        self._move_fluid_in_all_channels_to_position(FLUID_POSITION_3)

    def _clear_fluid_in_all_channels_from_target_B_and_C_and_fluid_mov_target_B(self):

        self.wait_for_serial_output(
            FMOV_ALL_BLADDERS_TARGET_THREE,
            timeout=360,
            test_step=True)

        self._clear_fluid_in_all_channels_to_position(FLUID_POSITION_4)

        self.sleep(MINIMAL_PAUSE)

        self._clear_fluid_in_all_channels_to_position(FLUID_POSITION_3)

        self.sleep(MINIMAL_PAUSE)

        self._move_fluid_in_all_channels_to_position(FLUID_POSITION_3)

    def _clear_fluid_in_all_channels_from_target_C_and_fluid_mov_target_C(self):

        self.wait_for_serial_output(
            FMOV_ALL_BLADDERS_TARGET_FOUR,
            timeout=360,
            test_step=True)

        self._clear_fluid_in_all_channels_to_position(FLUID_POSITION_4)

        self.sleep(MINIMAL_PAUSE)

        self._move_fluid_in_all_channels_to_position(FLUID_POSITION_4)

    def self_check_before_covid_sero(self):

        # wait for heating complete
        self._wait_for_heating_complete()

        self._simulate_bladder_movements()

        self._wait_for_head_homed_ack()

        self._turn_off_leds()

        self._wait_for_add_sample_indication()

    def covid_prepare_strip_for_wet_scan(self):

        self.wait_for_serial_output(SPSC_COMMAND_ACCEPTED,
                                    timeout=240,
                                    error_condition=SCRIPT_RUNNER_ERROR)

        self.wait_for_serial_output(THRESH_CHECK_OK_MESSAGE,
                                    test_step=False,
                                    timeout=60,
                                    error_condition=ERROR_THRESH_CHECK_FAILED)

        self._simulate_fluid_mov_in_all_channels_to_target_A_and_B()

        for i in range(4):
            self.wait_for_serial_output(FMIX_COMMAND_INDICATOR, timeout=120, test_step=True)

            self._clear_fluid_in_all_channels_from_target_B_and_C_and_fluid_mov_target_B()

        self.wait_for_serial_output('RSP:{TYPE:HTR',
                                    test_step=False,
                                    timeout=320)

        self._simulate_fluid_mov_in_all_channels_to_target_c()

        for i in range(3):
            self.wait_for_serial_output(FMIX_COMMAND_INDICATOR, timeout=120, test_step=True)

            self._clear_fluid_in_all_channels_from_target_C_and_fluid_mov_target_C()

        self.wait_for_serial_output(PVREL_INDICATOR,
                                    timeout=240,
                                    error_condition=SCRIPT_RUNNER_ERROR)

        self._simulate_fluid_return_for_all_channels()

        # Turn on LEDs for wet spatial spectrometer scan.
        self.wait_for_serial_output(SPSC_COMMAND_ACCEPTED,
                                    timeout=240,
                                    error_condition=SCRIPT_RUNNER_ERROR)

    def run_covid_sequence(self, positive=True):

        self.covid_prepare_strip_for_wet_scan()

        if positive:
            self._turn_on_covid_sample_leds()
        else:
            self._turn_on_low_covid_sample_leds()

        self.wait_for_serial_output(QOS_OK_MESSAGE,
                                    test_step=False,
                                    timeout=60)

        self.wait_for_serial_output(SCRIPT_COMPLETE,
                                    timeout=90,
                                    error_condition=SCRIPT_RUNNER_ERROR)

        test_complete = self.wait_for_serial_output(TEST_SAVE_AND_UPLOAD,
                                                    timeout=60,
                                                    test_step=False,
                                                    error_condition=ERROR_IMMUNO_PROCESSING)

        set_OHCT_position(1)
        self._turn_off_sample_leds()

        return test_complete

    def run_covid_sequence_and_get_optical_values(self):

        self.covid_prepare_strip_for_wet_scan()

        self._turn_on_covid_sample_leds()

        self.wait_for_serial_output(QOS_COMMAND,
                                    test_step=False,
                                    timeout=60)

        output = self.wait_for_serial_output(SCRIPT_COMPLETE,
                                             timeout=90,
                                             error_condition=SCRIPT_RUNNER_ERROR)

        if not output:
            return False, []

        optical_signal_params = self._get_optical_signal_params(output)

        thresh_val_list = self._get_thresh_params(output)

        test_complete = self.wait_for_serial_output(TEST_SAVE_AND_UPLOAD,
                                                    timeout=60,
                                                    test_step=False,
                                                    error_condition=ERROR_IMMUNO_PROCESSING)

        set_OHCT_position(1)
        self._turn_off_sample_leds()

        return test_complete, optical_signal_params, thresh_val_list

    def run_covid_sequence_with_varying_leds(self, led_varying_intensity, expected_msg=SCRIPT_COMPLETE):

        self.covid_prepare_strip_for_wet_scan()

        self._turn_on_varying_intensity_covid_sample_leds(led_varying_intensity)

        self.wait_for_serial_output(QOS_OK_MESSAGE,
                                    test_step=False,
                                    timeout=60)

        test_complete = self.wait_for_serial_output(expected_msg,
                                    timeout=90,
                                    error_condition=SCRIPT_RUNNER_ERROR)

        self.wait_for_serial_output(TEST_SAVE_AND_UPLOAD,
                                                    timeout=60,
                                                    test_step=False,
                                                    error_condition=ERROR_QOS_PROCESSING)

        set_OHCT_position(1)
        self._turn_off_sample_leds()

        return test_complete

    def covid_sero_setup_with_patient_user_setup(self,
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

        self._turn_on_leds()

        self._select_test_sample_type_covid_sero(sample)

    def covid_sero_setup_with_patient_details_no_fluid_move(self,
                                                            log_in=True,
                                                            home_screen=True,
                                                            scan_lot_file=True,
                                                            patient_id=None,
                                                            first_name=None,
                                                            last_name=None,
                                                            sample='Plasma',
                                                            skip_door_close=False):

        self.covid_sero_setup_with_patient_user_setup(log_in, home_screen, scan_lot_file,
                                                      patient_id, first_name, last_name,
                                                      sample)

        time_before_strip_prep = time()
        self.self_check_before_immuno()
        time_before_add_sample = time()

        self._add_sample_immuno()

        is_within_timeout_tolerance = False

        if skip_door_close:

            time_difference = self.get_response_time_for_dclose_timeout()

            self.logging.info('Timeout is: {}'.format(time_difference))

            if DOOR_CLOSE_TIMEOUT - DCLOSE_TOL < float(time_difference) < DOOR_CLOSE_TIMEOUT + DCLOSE_TOL:
                is_within_timeout_tolerance = True
        else:
            self._close_the_door()

        return (is_within_timeout_tolerance, [time_before_strip_prep, time_before_add_sample])

    def covid_sero_setup_with_patient_details(self,
                                              log_in=True,
                                              home_screen=True,
                                              scan_lot_file=True,
                                              patient_id=None,
                                              first_name=None,
                                              last_name=None,
                                              sample='Plasma',
                                              skip_door_close=False,
                                              ohct_filter=1):

        self.logging.info(sample)

        is_within_timeout_tolerance, time_stamps = self.covid_sero_setup_with_patient_details_no_fluid_move(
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

        return is_within_timeout_tolerance, time_stamps

    def covid_sero_setup_no_patient_details(self, log_in=True,
                                            home_screen=True,
                                            scan_lot_file=True,
                                            sample='Plasma',
                                            ohct_filter=1):

        is_within_timeout_tolerance, time_stamps = self.covid_sero_setup_with_patient_details(log_in=log_in,
                                                                                              home_screen=home_screen,
                                                                                              scan_lot_file=scan_lot_file,
                                                                                              sample=sample,
                                                                                              ohct_filter=ohct_filter)

        return is_within_timeout_tolerance, time_stamps

    def qc_setup_no_fluid_move(self,
                               log_in=True,
                               home_screen=True,
                               scan_lot_file=True,
                               lot_number=QC_LEVEL_2_LOT_NUMBER_COVID_AB):

        if log_in:
            self.do_login_user()

        if home_screen:
            self._select_qc_test_from_home_screen()

        self._open_door_and_insert_strip(scan_lot_file=scan_lot_file)

        self._turn_on_leds()

        self._select_qc_level_and_qc_lot_number(lot_number=lot_number)

        self.self_check_before_immuno()

        self._add_sample_immuno()

        self._close_the_door()

    def qc_setup_covid_ab(self,
                          log_in=True,
                          home_screen=True,
                          scan_lot_file=True,
                          lot_number=QC_LEVEL_2_LOT_NUMBER_COVID_AB,
                          ohct_filter=1):

        self.qc_setup_no_fluid_move(log_in=log_in,
                                    home_screen=home_screen,
                                    scan_lot_file=scan_lot_file,
                                    lot_number=lot_number)

        self._perform_wet_ohct_measurements(ohct_filter)

    def get_calibrated_covid_sero_assay_values(self):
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

    def get_thresh_block_percentage_values(self, thresh_values):
        thresh_val_results = []

        for idx in range(len(thresh_values)):
            thresh_val_results.append(thresh_values[idx][1])

        return thresh_val_results

    def get_thresh_block_absolute_values(self, thresh_values):
        thresh_val_results = []

        for idx in range(1, len(thresh_values)):
            thresh_val_results.append(thresh_values[idx][2])

        return thresh_val_results

    def get_covid_sero_qualitative_result_from_TR(self):

        """ Extract the qualitative result from result blocks 1, 5, and 6.
            This corresponds to Result Index 2, 6, and 7 in lot file.
        """

        assay_name_2, result_2 = self.get_qualitative_results_from_tr(block_number=1)
        assay_name_6, result_6 = self.get_qualitative_results_from_tr(block_number=5)
        assay_name_7, result_7 = self.get_qualitative_results_from_tr(block_number=6)

        return (assay_name_2, assay_name_6, assay_name_7, result_2, result_6, result_7)

    def get_covid_sero_qualitative_result_from_TR_EUA(self):
        """ Extract the qualitative result from result blocks 1, 2, and 5.
            This corresponds to Result Index 2, 3, and 6 in lot file.
        """

        assay_name_2, result_2 = self.get_qualitative_results_from_tr(block_number=1)
        assay_name_3, result_3 = self.get_qualitative_results_from_tr(block_number=2)
        assay_name_6, result_6 = self.get_qualitative_results_from_tr(block_number=5)

        return (assay_name_2, assay_name_3, assay_name_6, result_2, result_3, result_6)

    def get_final_covid_result_from_TR(self):
        ''' Print the latest test result for this run and the final result.
            Final result is stored in result index 6 - which is 5 in TR file.
        '''

        tr_list = TestResultList().get_list_of_results()
        tr_list.sort(reverse=True)
        test_result_set = tr_list[0]

        tr_file = TestResultFile(test_result_set)

        final_result = tr_file.result_x_raw_value(block_number=5)

        final_result = round(final_result, 3)

        self.logging.info('SARS-CoV-2 Total Ab result: {}'.format(final_result))

        return final_result

    def get_final_qualitative_covid_result_from_TR(self):
        ''' Print the latest test result for this run and the final qualitative result.
            Final result is stored in result index 6 - which is 5 in TR file.
        '''

        tr_list = TestResultList().get_list_of_results()
        tr_list.sort(reverse=True)
        test_result_set = tr_list[0]

        tr_file = TestResultFile(test_result_set)

        final_qual_result = tr_file.result_x_qualitative_result_text(block_number=5)

        self.logging.info('SARS-CoV-2 Total Ab qualitative result: {}'.format(final_qual_result))

        return final_qual_result

    def retrieve_thresholding_error_code_from_TR(self):
        ''' Print the latest test result for this run and the final result.
        '''

        tr_list = TestResultList().get_list_of_results()
        tr_list.sort(reverse=True)
        test_result_set = tr_list[0]

        tr_file = TestResultFile(test_result_set)

        error_code = tr_file.result_x_error_code(block_number=5)

        self.logging.info(error_code)

        return error_code

    def get_thresh_block_range_values_from_lotfile(self):
        """Open lot file and read out thresholding range parameters.
        """
        lf = LotFileFromDevice()
        lf.read_lot_file(wrapped_command="file lfopen {}".format(LOT_FILE))
        thresh_block_range_values = lf.get_result_thresh_block_range_values(result_index="6")

        self.logging.info('Thresholding with Percentage Block values: {}'.format(thresh_block_range_values))

        return thresh_block_range_values

    def get_thresh_block_high_values_from_lotfile(self):
        """Open lot file and read out thresholding high parameters.
        """
        lf = LotFileFromDevice()
        lf.read_lot_file(wrapped_command="file lfopen {}".format(LOT_FILE))
        thresh_block_high_values = lf.get_result_thresh_block_high_values(result_index="6")

        self.logging.info('Thresholding with Percentage Block values: {}'.format(thresh_block_high_values))

        return thresh_block_high_values

    def catch_maximum_difference_error(self):

        test_complete_with_error = self.wait_for_serial_output(ERROR_THRESHOLD_MAX_DIFF_EXCEEDED,
                                                               timeout=60,
                                                               test_step=False)

        set_OHCT_position(1)
        self._turn_off_sample_leds()

        return test_complete_with_error

    def get_assay_type_numbers_from_lot_file(self):
        """Open lot file and read out assay type number from assay identification parameters.
        """
        lf = LotFileFromDevice()
        lf.read_lot_file(wrapped_command="file lfopen {}".format(LOT_FILE))

        return [
            lf.get_assay_type_from_assay_ident_params(assay_index_number="1"),  # assay type number for assay 1
            lf.get_assay_type_from_assay_ident_params(assay_index_number="2"),  # assay type number for assay 2
            lf.get_assay_type_from_assay_ident_params(assay_index_number="3"),  # assay type number for assay 3
            lf.get_assay_type_from_assay_ident_params(assay_index_number="4"),  # assay type number for assay 4
            lf.get_assay_type_from_assay_ident_params(assay_index_number="5"),  # assay type number for assay 5
            lf.get_assay_type_from_assay_ident_params(assay_index_number="6"),  # assay type number for assay 6
        ]

    def get_assay_name_and_identification_number_values(self):
        """Open lot file and read out assay name and assay identification number from quantitative results params
        values.
        """
        lf = LotFileFromDevice()
        lf.read_lot_file(wrapped_command="file lfopen {}".format(LOT_FILE))
        return [
            lf.get_name_and_assay_identification_number_from_lot_file(result_index_number="1"),
            lf.get_name_and_assay_identification_number_from_lot_file(result_index_number="2"),
            lf.get_name_and_assay_identification_number_from_lot_file(result_index_number="3"),
            lf.get_name_and_assay_identification_number_from_lot_file(result_index_number="4"),
        ]
