from __future__ import absolute_import

import inspect
import os
from time import time

from framework.GPIO.servo_driver import set_OHCT_position
from framework.assay_general.constants import (PVREL_INDICATOR, TEST_SAVE_AND_UPLOAD,
                                               DOOR_CLOSE_TIMEOUT, DCLOSE_TOL,
                                               ANIM_MIN_WAIT, SCRIPT_COMPLETE, SCRIPT_RUNNER_ERROR)
from framework.config.ui_strings import UI_STRINGS
from framework.immuno.base_test_immuno import ERROR_IMMUNO_PROCESSING, BaseTestImmuno
from framework.immuno.immuno_constants import (SPSC_COMMAND_ACCEPTED, THRESH_CHECK_OK_MESSAGE,
                                               ERROR_THRESH_CHECK_FAILED, QOS_OK_MESSAGE, RESULT_CHECK_OK_MESSAGE,
                                               QC_LEVEL_2_LOT_NUMBER_COVID_AG_FLU, QOS_COMMAND,
                                               ERROR_TEST_CONTROL_FAIL, LED_AS_COVID_WHITE_VALUE_0,
                                               LED_AS_COVID_WHITE_VALUE_1, LED_AS_COVID_WHITE_VALUE_2,
                                               LED_AS_COVID_WHITE_VALUE_3, LED_AS_COVID_LOW_WHITE_VALUE_1,
                                               LED_AS_COVID_LOW_WHITE_VALUE_2, LED_AS_COVID_LOW_WHITE_VALUE_3)
from framework.test.nottest import nottest

MINIMAL_PAUSE = 1.5


class BaseTestCovidAntiFlu(BaseTestImmuno):

    @classmethod
    def setup_class(cls, nfc_tag='', nfc_fail_hard=False, **kwargs):
        file_path = None
        # Get the file path of the test class
        test_class_file_path = inspect.getfile(cls)
        cls.logging.info('test_class_file_path: {}'.format(test_class_file_path))

        # Get the folder name of the test class
        folder_name = os.path.basename(os.path.dirname(test_class_file_path))
        cls.logging.info('Folder name: {}'.format(folder_name))

        # Determine the nfc_tag based on the folder name
        if '38' in folder_name:
            nfc_tag = 'valid_covid_anti_flu_38_tag_1000243.txt'
        else:
            nfc_tag = 'valid_covid_anti_flu_42_tag_1000243.txt'

        if nfc_tag == 'valid_covid_anti_flu_42_tag_1000243.txt':
            file_path = "covid_flu_binaries/covid_flu_42_binaries/Master_Covid_Anti_Flu_42_1000243.lct"
        elif nfc_tag == 'valid_covid_anti_flu_38_tag_1000243.txt':
            file_path = "covid_flu_binaries/covid_flu_38_binaries/Master_Covid_Anti_Flu_38_1000243.lct"

        cls.generate_lcf_bin_files(file_path=file_path)
        super(BaseTestCovidAntiFlu, cls).setup_class(nfc_tag=nfc_tag, nfc_fail_hard=False,
                                                     assay='covid_anti_flu')

    @nottest
    def _select_test_sample_type_covid_antigen_flu(self, sample='Nasal'):
        self.wait_for_serial_output(UI_STRINGS.SELECT_SAMPLE_TYPE_SCREEN, test_step=True)
        if sample == 'Nasal':
            self.touch_ui_object(self.po.popups.select_nasal_covid_anti_flu)
        elif sample == 'Nasopharyngeal':
            self.touch_ui_object(self.po.popups.select_np_covid_anti_flu)
        else:
            message = "Incorrect sample type passed: '{}'".format(sample)
            self.logging.error(message)
            raise ValueError(message)

        self.sleep(ANIM_MIN_WAIT)
        self.touch_ui_object(self.po.popups.confirm_button)


    def covid_antigen_flu_setup_with_patient_user_setup(self,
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

        self._select_test_sample_type_covid_antigen_flu(sample)


    def covid_antigen_flu_setup_with_patient_details_no_fluid_move(self,
                                                                   log_in=True,
                                                                   home_screen=True,
                                                                   scan_lot_file=True,
                                                                   patient_id=None,
                                                                   first_name=None,
                                                                   last_name=None,
                                                                   sample='Nasal',
                                                                   skip_door_close=False):

        self.covid_antigen_flu_setup_with_patient_user_setup(log_in,
                                                             home_screen,
                                                             scan_lot_file,
                                                             patient_id,
                                                             first_name,
                                                             last_name,sample)

        time_before_strip_prep = time()
        self.self_check_before_covid_antigen_flu()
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


    def covid_antigen_flu_setup_with_patient_details(self,
                                                     log_in=True,
                                                     home_screen=True,
                                                     scan_lot_file=True,
                                                     patient_id=None,
                                                     first_name=None,
                                                     last_name=None,
                                                     sample='Nasal',
                                                     skip_door_close=False):

        self.logging.info(sample)

        is_within_timeout_tolerance, time_stamps = self.covid_antigen_flu_setup_with_patient_details_no_fluid_move(log_in=log_in,
                                                                                                                   home_screen=home_screen,
                                                                                                                   scan_lot_file=scan_lot_file,
                                                                                                                   patient_id=patient_id,
                                                                                                                   first_name=first_name,
                                                                                                                   last_name=last_name,
                                                                                                                   sample=sample,
                                                                                                                   skip_door_close=skip_door_close)

        return is_within_timeout_tolerance, time_stamps


    def covid_antigen_flu_setup_no_patient_details(self,
                                                   log_in=True,
                                                   home_screen=True,
                                                   scan_lot_file=True,
                                                   sample='Nasal'):

        is_within_timeout_tolerance, time_stamps = self.covid_antigen_flu_setup_with_patient_details(log_in=log_in,
                                                                                                     home_screen=home_screen,
                                                                                                     scan_lot_file=scan_lot_file,
                                                                                                     sample=sample)

        return is_within_timeout_tolerance, time_stamps


    def self_check_before_covid_antigen_flu(self):
        self._simulate_bladder_movements()

        # wait for heating complete
        self._wait_for_heating_complete()

        self._wait_for_add_sample_indication()


    def run_covid_antigen_flu_sequence(self, positive=True, test_control_fail=False):

        self.wait_for_serial_output(SPSC_COMMAND_ACCEPTED,
                                    timeout=240,
                                    error_condition=SCRIPT_RUNNER_ERROR,
                                    test_step=True)

        self.wait_for_serial_output(THRESH_CHECK_OK_MESSAGE,
                                    test_step=True,
                                    timeout=60,
                                    error_condition=ERROR_THRESH_CHECK_FAILED)

        self._simulate_fluid_mov_in_channels_to_target_a(wait_for_fmix=True)

        self.wait_for_serial_output(SPSC_COMMAND_ACCEPTED,
                                    timeout=120,
                                    error_condition=SCRIPT_RUNNER_ERROR,
                                    test_step=True)

        if positive:
            self._turn_on_sample_leds(value_0=LED_AS_COVID_WHITE_VALUE_0,
                                      value_1=LED_AS_COVID_WHITE_VALUE_1,
                                      value_2=LED_AS_COVID_WHITE_VALUE_2,
                                      value_3=LED_AS_COVID_WHITE_VALUE_3)
        else:
            self._turn_on_low_sample_leds(value_0=LED_AS_COVID_WHITE_VALUE_0,
                                          value_1=LED_AS_COVID_LOW_WHITE_VALUE_1,
                                          value_2=LED_AS_COVID_LOW_WHITE_VALUE_2,
                                          value_3=LED_AS_COVID_LOW_WHITE_VALUE_3)

        self.wait_for_serial_output(QOS_OK_MESSAGE,
                                    test_step=True,
                                    timeout=60)

        self.wait_for_serial_output(RESULT_CHECK_OK_MESSAGE,
                                    test_step=True,
                                    timeout=60,
                                    error_condition=ERROR_THRESH_CHECK_FAILED)

        self._simulate_fluid_mov_in_channels_to_target_b(wait_for_fmix=True)

        self.wait_for_serial_output('RSP:{TYPE:HTR',
                                    test_step=True,
                                    timeout=320)

        self.wait_for_serial_output(PVREL_INDICATOR,
                                    test_step=True,
                                    timeout=120,
                                    error_condition=SCRIPT_RUNNER_ERROR)

        self._simulate_fluid_return_for_all_channels()

        self.wait_for_serial_output(SPSC_COMMAND_ACCEPTED,
                                    test_step=True,
                                    timeout=240,
                                    error_condition=SCRIPT_RUNNER_ERROR)

        self.wait_for_serial_output(QOS_OK_MESSAGE,
                                    test_step=True,
                                    timeout=60)

        self.wait_for_serial_output(SCRIPT_COMPLETE,
                                    timeout=120,
                                    error_condition=SCRIPT_RUNNER_ERROR,
                                    test_step=False)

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

    def get_list_of_expected_displayed_result_assays(self):

        NOT_DISPLAYED = 0
        DISPLAYED = 1

        # Result indexes for each assay
        SARS_COV_2_Ag_RESULT_IDX = 1
        FLU_A_RESULT_IDX = 2
        FLU_B_RESULT_IDX = 3
        CONTROL_RESULT = 4

        return [DISPLAYED * SARS_COV_2_Ag_RESULT_IDX,
                DISPLAYED * FLU_A_RESULT_IDX,
                DISPLAYED * FLU_B_RESULT_IDX,
                NOT_DISPLAYED * CONTROL_RESULT,
                ]


    def qc_setup_no_fluid_move(self,
                               log_in=True,
                               home_screen=True,
                               scan_lot_file=True,
                               lot_number=QC_LEVEL_2_LOT_NUMBER_COVID_AG_FLU):

        if log_in:
            self.do_login_user()

        if home_screen:
            self._select_qc_test_from_home_screen()

        self._open_door_and_insert_strip(scan_lot_file=scan_lot_file)

        self._select_qc_level_and_qc_lot_number(lot_number=lot_number)

        self.self_check_before_covid_antigen_flu()

        self._add_sample_immuno()

        self._close_the_door()


    def qc_setup_covid_ag_flu(self,
                              log_in=True,
                              home_screen=True,
                              scan_lot_file=True,
                              lot_number=QC_LEVEL_2_LOT_NUMBER_COVID_AG_FLU):

        self.qc_setup_no_fluid_move(log_in=log_in,
                                    home_screen=home_screen,
                                    scan_lot_file=scan_lot_file,
                                    lot_number=lot_number)


    def run_covid_antigen_flu_sequence_and_get_optical_values(self, before_fmix = False):

        self.wait_for_serial_output(SPSC_COMMAND_ACCEPTED,
                                    timeout=240,
                                    error_condition=SCRIPT_RUNNER_ERROR,
                                    test_step=True)

        self.wait_for_serial_output(THRESH_CHECK_OK_MESSAGE,
                                    test_step=True,
                                    timeout=60,
                                    error_condition=ERROR_THRESH_CHECK_FAILED)

        self._simulate_fluid_mov_in_channels_to_target_a(wait_for_fmix=True)

        self.wait_for_serial_output(SPSC_COMMAND_ACCEPTED,
                                    timeout=240,
                                    error_condition=SCRIPT_RUNNER_ERROR,
                                    test_step=True)

        self.wait_for_serial_output(QOS_COMMAND,
                                    test_step=True,
                                    timeout=60)

        output = self.wait_for_serial_output(RESULT_CHECK_OK_MESSAGE,
                                                 test_step=True,
                                                 timeout=60)

        self.wait_for_serial_output('RSP:{TYPE:HTR',
                                    test_step=True,
                                    timeout=320)

        self._simulate_fluid_mov_in_channels_to_target_b(wait_for_fmix=True)

        self.wait_for_serial_output('RSP:{TYPE:HTR',
                                    test_step=True,
                                    timeout=320)

        self.wait_for_serial_output(PVREL_INDICATOR,
                                    timeout=120,
                                    error_condition=SCRIPT_RUNNER_ERROR,
                                    test_step=True)

        self._simulate_fluid_return_for_all_channels()

        # Turn on LEDs for wet spatial spectrometer scan.
        self.wait_for_serial_output(SPSC_COMMAND_ACCEPTED,
                                    timeout=120,
                                    error_condition=SCRIPT_RUNNER_ERROR,
                                    test_step=True)

        self._turn_on_sample_leds(value_0=LED_AS_COVID_WHITE_VALUE_0,
                                  value_1=LED_AS_COVID_WHITE_VALUE_1,
                                  value_2=LED_AS_COVID_WHITE_VALUE_2,
                                  value_3=LED_AS_COVID_WHITE_VALUE_3)

        self.wait_for_serial_output(QOS_COMMAND,
                                    test_step=True,
                                    timeout=60)

        if before_fmix:
            self.wait_for_serial_output(SCRIPT_COMPLETE,
                                        timeout=30,
                                        test_step=True)
        else:
            output = self.wait_for_serial_output(SCRIPT_COMPLETE,
                                                 timeout=30,
                                                 test_step=True)

        optical_signal_params = self._get_optical_signal_params(output)

        test_complete = self.wait_for_serial_output(TEST_SAVE_AND_UPLOAD,
                                                    timeout=60,
                                                    test_step=True,
                                                    error_condition=ERROR_IMMUNO_PROCESSING)

        self._turn_off_sample_leds()

        return test_complete, optical_signal_params

