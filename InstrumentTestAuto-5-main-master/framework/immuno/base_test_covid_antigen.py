"""
Basic class to incorporate methods needed for the new assay tests.
Focusing on Immuno Assay - Covid Antigen

Ref: 8256 0596 Embedded Application APIs
Ref: S-RD-DOUT-00128 Immunoassay Workflow Definition Document
Ref: S-RD-DOUT-00230 SARS-CoV-2 IgGIgM Assay Proc Spec

"""
from __future__ import absolute_import

from time import time

from framework.GPIO.servo_driver import set_OHCT_position
from framework.assay_general.TR_File import TestResultFile
from framework.assay_general.TR_List import TestResultList
from framework.assay_general.constants import (TEST_SAVE_AND_UPLOAD, SCRIPT_COMPLETE, PVREL_INDICATOR,
                                               ANIM_MIN_WAIT, DOOR_CLOSE_TIMEOUT,
                                               DCLOSE_TOL)
from framework.config.ui_strings import UI_STRINGS
from framework.immuno.base_test_covid_sero import ERROR_IMMUNO_PROCESSING
from framework.immuno.base_test_immuno import BaseTestImmuno
from framework.immuno.immuno_constants import (FMIX_COMMAND_INDICATOR, SPSC_COMMAND_ACCEPTED, FLUID_MOVEMENT_WAIT,
                                               ERROR, FLUID_POSITION_2, FLUID_POSITION_3, FLUID_POSITION_4,
                                               FMOV_ALL_BLADDERS_TARGET_TWO, FMOV_ALL_BLADDERS_TARGET_THREE,
                                               FMOV_ALL_BLADDERS_TARGET_FOUR, THRESH_CHECK_OK_MESSAGE,
                                               ERROR_THRESH_CHECK_FAILED, AOS_COMMAND,
                                               QOS_OK_MESSAGE, QOS_COMMAND,
                                               ERROR_THRESHOLD_HIGH_SENSITIVITY_MAX_DIFF_EXCEEDED,
                                               QC_LEVEL_2_LOT_NUMBER_COVID_AG)
from framework.test.nottest import nottest

MINIMAL_PAUSE = 1.5


class BaseTestCovidAnti(BaseTestImmuno):

    @classmethod
    def setup_class(cls, nfc_tag='valid_covid_anti_tag_1000243.txt', nfc_fail_hard=False, **kwargs):
        cls.generate_lcf_bin_files(file_path="covid_binaries/covid_anti/Master_Covid_Anti_1000243.lct")
        super(BaseTestCovidAnti, cls).setup_class(nfc_tag=nfc_tag, nfc_fail_hard=nfc_fail_hard, assay='covid_anti')

    @nottest
    def _select_test_sample_type_covid_antigen(self, sample='Nasal'):
        self.wait_for_serial_output(UI_STRINGS.SELECT_SAMPLE_TYPE_SCREEN, test_step=True)
        if sample == 'Nasal':
            self.touch_ui_object(self.po.popups.select_nasal_covid_anti)
        elif sample == 'Nasopharyngeal':
            self.touch_ui_object(self.po.popups.select_np_covid_anti)
        else:
            message = "Incorrect sample type passed: '{}'".format(sample)
            self.logging.error(message)
            raise ValueError(message)

        self.sleep(ANIM_MIN_WAIT)
        self.touch_ui_object(self.po.popups.confirm_button)

    def _simulate_fluid_mov_in_all_channels_to_target_b(self):

        self.wait_for_serial_output(
            FMOV_ALL_BLADDERS_TARGET_THREE,
            timeout=120,
            test_step=True)

        # Short delay before sending fluid movement signal
        self.sleep(FLUID_MOVEMENT_WAIT)

        # Simulate movement to target position three - FLuid is at third contact.
        self._move_fluid_in_all_channels_to_position(FLUID_POSITION_3)

        self.wait_for_serial_output(
            FMIX_COMMAND_INDICATOR,
            timeout=120,
            test_step=True)

    def _simulate_fluid_mov_in_all_channels_to_target_c(self):

        self.wait_for_serial_output(
            FMIX_COMMAND_INDICATOR,
            timeout=120,
            test_step=True)

        self.wait_for_serial_output(
            FMOV_ALL_BLADDERS_TARGET_FOUR,
            timeout=120,
            test_step=True)

        # Short delay before sending fluid movement signal
        self.sleep(FLUID_MOVEMENT_WAIT)

        # Simulate movement to target position three - FLuid is at third contact.
        self._move_fluid_in_all_channels_to_position(FLUID_POSITION_4)

        self.wait_for_serial_output(
            FMIX_COMMAND_INDICATOR,
            timeout=120,
            test_step=True)

    def _simulate_fluid_mov_in_all_channels_to_target_A_and_B(self):

        self.wait_for_serial_output(
            FMOV_ALL_BLADDERS_TARGET_TWO,
            timeout=30,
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

        # Simulate movement to target position three - Fluid is at second contact.
        self._move_fluid_in_all_channels_to_position(FLUID_POSITION_3)

    def _simulate_bladder_movements_for_antigen(self):
        self.simulate_strip_movements_until_log_event("TYPE:HTR, STATUS:OK_COMMAND_ACCEPTED",
                                                      90, test_step=True)

    def self_check_before_covid_antigen(self):
        self._simulate_bladder_movements()

        # wait for heating complete
        self._wait_for_heating_complete()

        self._turn_off_leds()

        self._wait_for_add_sample_indication()

    def run_covid_antigen_sequence(self, positive=True):

        self.wait_for_serial_output(SPSC_COMMAND_ACCEPTED,
                                    timeout=240,
                                    error_condition=ERROR)

        self.wait_for_serial_output(THRESH_CHECK_OK_MESSAGE,
                                    test_step=False,
                                    timeout=60,
                                    error_condition=ERROR_THRESH_CHECK_FAILED)

        self._simulate_fluid_mov_in_all_channels_to_target_b()

        self.wait_for_serial_output('RSP:{TYPE:HTR',
                                    test_step=False,
                                    timeout=320)

        self.wait_for_serial_output(PVREL_INDICATOR,
                                    timeout=120,
                                    error_condition=ERROR)

        self._simulate_fluid_return_for_all_channels()

        # Turn on LEDs for wet spatial spectrometer scan.
        self.wait_for_serial_output(SPSC_COMMAND_ACCEPTED,
                                    timeout=120,
                                    error_condition=ERROR)
        if positive:
            self._turn_on_covid_sample_leds()
        else:
            self._turn_on_low_covid_sample_leds()

        self.wait_for_serial_output(QOS_OK_MESSAGE,
                                    test_step=False,
                                    timeout=60)

        self.wait_for_serial_output(SCRIPT_COMPLETE,
                                    timeout=90,
                                    error_condition=ERROR)

        test_complete = self.wait_for_serial_output(TEST_SAVE_AND_UPLOAD,
                                                    timeout=60,
                                                    test_step=False,
                                                    error_condition=ERROR_IMMUNO_PROCESSING)

        set_OHCT_position(1)
        self._turn_off_sample_leds()

        return test_complete

    def run_covid_antigen_sequence_and_get_optical_values(self):

        self.wait_for_serial_output(SPSC_COMMAND_ACCEPTED,
                                    timeout=240,
                                    error_condition=ERROR)

        self.wait_for_serial_output(THRESH_CHECK_OK_MESSAGE,
                                    test_step=False,
                                    timeout=60,
                                    error_condition=ERROR_THRESH_CHECK_FAILED)

        self._simulate_fluid_mov_in_all_channels_to_target_b()

        self.wait_for_serial_output('RSP:{TYPE:HTR',
                                    test_step=False,
                                    timeout=320)

        self.wait_for_serial_output(PVREL_INDICATOR,
                                    timeout=120,
                                    error_condition=ERROR)

        self._simulate_fluid_return_for_all_channels()

        # Turn on LEDs for wet spatial spectrometer scan.
        self.wait_for_serial_output(SPSC_COMMAND_ACCEPTED,
                                    timeout=120,
                                    error_condition=ERROR)

        self._turn_on_covid_sample_leds()

        self.wait_for_serial_output(QOS_COMMAND,
                                    test_step=False,
                                    timeout=60)

        output = self.wait_for_serial_output(AOS_COMMAND,
                                             test_step=False,
                                             timeout=30)

        if not output:
            return False, []

        optical_signal_params = self._get_optical_signal_params(output)

        self.wait_for_serial_output(SCRIPT_COMPLETE,
                                    timeout=90,
                                    error_condition=ERROR)

        test_complete = self.wait_for_serial_output(TEST_SAVE_AND_UPLOAD,
                                                    timeout=60,
                                                    test_step=False,
                                                    error_condition=ERROR_IMMUNO_PROCESSING)

        set_OHCT_position(1)
        self._turn_off_sample_leds()

        return test_complete, optical_signal_params

    def run_covid_antigen_sequence_with_varying_leds(self, led_varying_intensity):

        self.wait_for_serial_output(SPSC_COMMAND_ACCEPTED,
                                    timeout=240,
                                    error_condition=ERROR)

        self.wait_for_serial_output(THRESH_CHECK_OK_MESSAGE,
                                    test_step=False,
                                    timeout=60,
                                    error_condition=ERROR_THRESH_CHECK_FAILED)

        self._simulate_fluid_mov_in_all_channels_to_target_b()

        self.wait_for_serial_output('RSP:{TYPE:HTR',
                                    test_step=False,
                                    timeout=320)

        self.wait_for_serial_output(PVREL_INDICATOR,
                                    timeout=120,
                                    error_condition=ERROR)

        self._simulate_fluid_return_for_all_channels()

        # Turn on LEDs for wet spatial spectrometer scan.
        self.wait_for_serial_output(SPSC_COMMAND_ACCEPTED,
                                    timeout=120,
                                    error_condition=ERROR)

        self._turn_on_varying_intensity_covid_sample_leds(led_varying_intensity)

        self.wait_for_serial_output(QOS_OK_MESSAGE,
                                    test_step=False,
                                    timeout=60)

        self.wait_for_serial_output(SCRIPT_COMPLETE,
                                    timeout=90,
                                    error_condition=ERROR)

        test_complete = self.wait_for_serial_output(TEST_SAVE_AND_UPLOAD,
                                                    timeout=60,
                                                    test_step=False,
                                                    error_condition=ERROR_IMMUNO_PROCESSING)

        set_OHCT_position(1)
        self._turn_off_sample_leds()

        return test_complete

    def catch_maximum_difference_error(self):

        test_complete_with_error = self.wait_for_serial_output(ERROR_THRESHOLD_HIGH_SENSITIVITY_MAX_DIFF_EXCEEDED,
                                                               timeout=60,
                                                               test_step=False)

        set_OHCT_position(1)
        self._turn_off_sample_leds()

        return test_complete_with_error

    def covid_antigen_setup_with_patient_user_setup(self,
                                                    log_in=True,
                                                    home_screen=True,
                                                    scan_lot_file=True,
                                                    patient_id=None,
                                                    first_name=None,
                                                    last_name=None,
                                                    sample='Nasal'):

        if log_in:
            self.do_login_user()

        if home_screen:
            self._select_patient_test_from_home_screen()

        self._add_patient_details(patient_id, first_name, last_name)

        self._open_door_and_insert_strip(scan_lot_file=scan_lot_file)

        self._turn_on_leds()

        self._select_test_sample_type_covid_antigen(sample)

    def covid_antigen_setup_with_patient_details_no_fluid_move(self,
                                                               log_in=True,
                                                               home_screen=True,
                                                               scan_lot_file=True,
                                                               patient_id=None,
                                                               first_name=None,
                                                               last_name=None,
                                                               sample='Nasal',
                                                               skip_door_close=False):

        self.covid_antigen_setup_with_patient_user_setup(log_in, home_screen, scan_lot_file,
                                                         patient_id, first_name, last_name,
                                                         sample)

        time_before_strip_prep = time()
        self.self_check_before_covid_antigen()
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

        return is_within_timeout_tolerance, [time_before_strip_prep, time_before_add_sample]

    def covid_antigen_setup_with_patient_details(self,
                                                 log_in=True,
                                                 home_screen=True,
                                                 scan_lot_file=True,
                                                 patient_id=None,
                                                 first_name=None,
                                                 last_name=None,
                                                 sample='Nasal',
                                                 skip_door_close=False):

        self.logging.info(sample)

        is_within_timeout_tolerance, time_stamps = self.covid_antigen_setup_with_patient_details_no_fluid_move(
            log_in=log_in,
            home_screen=home_screen,
            scan_lot_file=scan_lot_file,
            patient_id=patient_id,
            first_name=first_name,
            last_name=last_name,
            sample=sample,
            skip_door_close=skip_door_close)

        if not skip_door_close:
            self._simulate_fluid_mov_in_channels_to_target_a()

        return is_within_timeout_tolerance, time_stamps

    def covid_antigen_setup_no_patient_details(self, log_in=True,
                                               home_screen=True,
                                               scan_lot_file=True,
                                               sample='Nasal'):

        is_within_timeout_tolerance, time_stamps = self.covid_antigen_setup_with_patient_details(log_in=log_in,
                                                                                                 home_screen=home_screen,
                                                                                                 scan_lot_file=scan_lot_file,
                                                                                                 sample=sample)

        return is_within_timeout_tolerance, time_stamps

    def get_thresholding_error_code_from_TR(self, block_number):
        """ Print the latest test result for this run and the final result.
        """

        tr_list = TestResultList().get_list_of_results()
        tr_list.sort(reverse=True)
        test_result_set = tr_list[0]

        tr_file = TestResultFile(test_result_set)

        error_code = tr_file.result_x_error_code(block_number)

        self.logging.info(error_code)

        return error_code

    def get_assay_name_from_TR(self, block_number):
        """ Extract the assay name from result block.
        """

        tr_list = TestResultList().get_list_of_results()
        tr_list.sort(reverse=True)
        test_result_set = tr_list[0]

        tr_file = TestResultFile(test_result_set)

        assay_name = tr_file.result_x_assay_name(block_number=block_number)

        return assay_name

    def qc_setup_no_fluid_move(self,
                               log_in=True,
                               home_screen=True,
                               scan_lot_file=True,
                               lot_number=QC_LEVEL_2_LOT_NUMBER_COVID_AG):

        if log_in:
            self.do_login_user()

        if home_screen:
            self._select_qc_test_from_home_screen()

        self._open_door_and_insert_strip(scan_lot_file=scan_lot_file)

        self._turn_on_leds()

        self._select_qc_level_and_qc_lot_number(lot_number=lot_number)

        self.self_check_before_covid_antigen()

        self._add_sample_immuno()

        self._close_the_door()

    def qc_setup_covid_ag(self,
                          log_in=True,
                          home_screen=True,
                          scan_lot_file=True,
                          lot_number=QC_LEVEL_2_LOT_NUMBER_COVID_AG):

        self.qc_setup_no_fluid_move(log_in=log_in,
                                    home_screen=home_screen,
                                    scan_lot_file=scan_lot_file,
                                    lot_number=lot_number)

        self._simulate_fluid_mov_in_channels_to_target_a()

    def get_list_of_expected_displayed_result_assays(self):

        NOT_DISPLAYED = 0
        DISPLAYED = 1

        # Result indexes for each assay
        SARS_COV_2_NP_Ag1_RESULT_IDX = 1
        SARS_COV_2_NP_Ag2_RESULT_IDX = 2
        SARS_COV_2_NP_Ag3_RESULT_IDX = 3
        CONTROL_RESULT = 4
        SARS_COV_2_Ag_RESULT_IDX = 5
        DIFFERENCE_CHECK_RESULT_IDX = 6

        return [NOT_DISPLAYED * SARS_COV_2_NP_Ag1_RESULT_IDX,
                NOT_DISPLAYED * SARS_COV_2_NP_Ag2_RESULT_IDX,
                NOT_DISPLAYED * SARS_COV_2_NP_Ag3_RESULT_IDX,
                NOT_DISPLAYED * CONTROL_RESULT,
                DISPLAYED * SARS_COV_2_Ag_RESULT_IDX,
                NOT_DISPLAYED * DIFFERENCE_CHECK_RESULT_IDX,
                ]
