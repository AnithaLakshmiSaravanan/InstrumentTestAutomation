'''
Doc ref: S-RD-DOUT-00693, HbA1c Assay Processing Specification.
'''

from __future__ import absolute_import
from time import time

from framework.config.ui_strings import UI_STRINGS
from framework.test.nottest import nottest

from framework.GPIO.servo_driver import set_OHCT_position
from framework.assay_general.constants import (ANIM_MIN_WAIT, DOOR_CLOSE_TIMEOUT,
                                               DCLOSE_TOL, PVREL_INDICATOR, SCRIPT_COMPLETE, TEST_SAVE_AND_UPLOAD,
                                               DELAY_INDICATOR, ADD_SAMPLE_INDICATOR, TPROGRESS_RSP)
from framework.immuno.base_test_covid_sero import ERROR_IMMUNO_PROCESSING
from framework.immuno.base_test_immuno import BaseTestImmuno
from framework.immuno.immuno_constants import (SPSC_COMMAND_ACCEPTED, ERROR, THRESH_CHECK_OK_MESSAGE,
                                               ERROR_THRESH_CHECK_FAILED,
                                               FMOV_ALL_BLADDERS_TARGET_TWO, FLUID_MOVEMENT_WAIT,
                                               FLUID_POSITION_2, QOS_OK_MESSAGE, RESULT_CHECK_OK_MESSAGE,
                                               FMOV_ALL_BLADDERS_TARGET_THREE, FLUID_POSITION_3,
                                               ERROR_TEST_CONTROL_FAIL, FMOV_ALL_BLADDERS_TARGET_FOUR, FLUID_POSITION_4,
                                               QC_LEVEL_2_LOT_NUMBER_HBA1C_SCHEME1, QC_LEVEL_2_LOT_NUMBER_HBA1C_SCHEME2)


class BaseTestHbA1c(BaseTestImmuno):

    @classmethod
    def setup_class(cls, nfc_tag='valid_HbA1c_tag_1000243.txt', nfc_fail_hard=False):
        cls.generate_lcf_bin_files(file_path='hba1c_binaries/assay_processing_lcfs/Master_HbA1c_1000243.lct')
        super(BaseTestHbA1c, cls).setup_class(nfc_tag=nfc_tag, nfc_fail_hard=nfc_fail_hard, assay='HbA1c')

    @nottest
    def _select_test_sample_type_HbA1c(self, sample='Capillary'):
        self.wait_for_serial_output(UI_STRINGS.SELECT_SAMPLE_TYPE_SCREEN, test_step=True)
        if sample == 'Capillary':
            self.touch_ui_object(self.po.popups.select_capillary_HbA1c)
        elif sample == 'Venous':
            self.touch_ui_object(self.po.popups.select_venous_HbA1c)

        self.sleep(ANIM_MIN_WAIT)
        self.touch_ui_object(self.po.popups.confirm_button)

    def HbA1c_setup_with_patient_user_setup(self,
                                            log_in=True,
                                            home_screen=True,
                                            scan_lot_file=True,
                                            patient_id=None,
                                            first_name=None,
                                            last_name=None,
                                            sample='Capillary'):

        if log_in:
            self.do_login_user()

        if home_screen:
            self._select_patient_test_from_home_screen()

        self._add_patient_details(patient_id, first_name, last_name)

        self._open_door_and_insert_strip(scan_lot_file=scan_lot_file)

        self._select_test_sample_type_HbA1c(sample)

    def HbA1c_setup_with_patient_details_no_fluid_move(self,
                                                       log_in=True,
                                                       home_screen=True,
                                                       scan_lot_file=True,
                                                       patient_id=None,
                                                       first_name=None,
                                                       last_name=None,
                                                       sample='Capillary',
                                                       skip_door_close=False):
        time_tprogress_start = None

        self.HbA1c_setup_with_patient_user_setup(log_in, home_screen, scan_lot_file,
                                                 patient_id, first_name, last_name, sample)

        time_before_strip_prep = time()
        self.self_check_before_HbA1c()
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
            self.wait_for_serial_output(wait_for_value=TPROGRESS_RSP)
            time_tprogress_start = time()

        return is_within_timeout_tolerance, [time_before_strip_prep, time_before_add_sample, time_tprogress_start]

    def HbA1c_setup_with_patient_details(self,
                                            log_in=True,
                                            home_screen=True,
                                            scan_lot_file=True,
                                            patient_id=None,
                                            first_name=None,
                                            last_name=None,
                                            sample='Capillary',
                                            skip_door_close=False,
                                            ohct_filter=1,
                                            expect_hct_fail=False):

        self.logging.info(sample)

        is_within_timeout_tolerance, time_stamps = self.HbA1c_setup_with_patient_details_no_fluid_move(log_in=log_in,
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

    def HbA1c_setup_no_patient_details(self, log_in=True,
                                        home_screen=True,
                                        scan_lot_file=True,
                                        sample='Capillary',
                                        ohct_filter=1):

        is_within_timeout_tolerance, time_stamps = self.HbA1c_setup_with_patient_details(log_in=log_in,
                                                                                            home_screen=home_screen,
                                                                                            scan_lot_file=scan_lot_file,
                                                                                            sample=sample,
                                                                                            ohct_filter=ohct_filter)

        return is_within_timeout_tolerance, time_stamps

    def self_check_before_HbA1c(self):

        self._wait_for_heating_complete()

        self._simulate_bladder_movements()

        self.wait_for_serial_output(SPSC_COMMAND_ACCEPTED,timeout=240, error_condition=ERROR)

        self.wait_for_serial_output(THRESH_CHECK_OK_MESSAGE,
                                    test_step=False,
                                    timeout=60,
                                    error_condition=ERROR_THRESH_CHECK_FAILED)

        self.wait_for_serial_output(
            ADD_SAMPLE_INDICATOR,
            timeout=240,
            test_step=True,
        )

    def _simulate_fluid_mov_in_all_channels_to_target_A_and_B(self):

        self.wait_for_serial_output(
            FMOV_ALL_BLADDERS_TARGET_TWO,
            timeout=240,
            test_step=True)

        # Short delay before sending fluid movement signal
        self.sleep(FLUID_MOVEMENT_WAIT)

        # Simulate movement to target position three - Fluid is at first contact.
        self._move_fluid_in_all_channels_to_position(FLUID_POSITION_2, timeout=30)

        self.wait_for_serial_output(
            FMOV_ALL_BLADDERS_TARGET_THREE,
            timeout=240,
            test_step=True)

        # Short delay before sending fluid movement signal
        self.sleep(FLUID_MOVEMENT_WAIT)

        # Simulate movement to target position three - FLuid is at second contact.
        self._move_fluid_in_all_channels_to_position(FLUID_POSITION_3, timeout=30)

    def _simulate_fluid_mov_in_all_channels_to_target_c(self):

        self.wait_for_serial_output(
            FMOV_ALL_BLADDERS_TARGET_FOUR,
            timeout=240,
            test_step=True)

        # Short delay before sending fluid movement signal
        self.sleep(FLUID_MOVEMENT_WAIT)

        # Simulate movement to target position three - FLuid is at second contact.
        self._move_fluid_in_all_channels_to_position(FLUID_POSITION_4, timeout=100)

    def run_HbA1c_sequence(self, positive=True, test_control_fail=False):

        self._simulate_fluid_mov_in_all_channels_to_target_A_and_B()

        self.wait_for_serial_output(SPSC_COMMAND_ACCEPTED,
                                    timeout=120,
                                    error_condition=ERROR,
                                    test_step=True)

        if positive:
            self._turn_on_sample_leds()
        else:
            self._turn_on_low_sample_leds()

        self.wait_for_serial_output(QOS_OK_MESSAGE,
                                    test_step=True,
                                    timeout=60)

        self.wait_for_serial_output(RESULT_CHECK_OK_MESSAGE,
                                    test_step=True,
                                    timeout=60,
                                    error_condition=ERROR_THRESH_CHECK_FAILED)

        self._simulate_fluid_mov_in_all_channels_to_target_c()

        self.wait_for_serial_output(PVREL_INDICATOR,
                                    test_step=True,
                                    timeout=140,
                                    error_condition=ERROR)

        self._simulate_fluid_return_for_all_channels(wait_for=DELAY_INDICATOR)

        self.wait_for_serial_output(SPSC_COMMAND_ACCEPTED,
                                    test_step=True,
                                    timeout=240,
                                    error_condition=ERROR)

        self.wait_for_serial_output(QOS_OK_MESSAGE,
                                    test_step=True,
                                    timeout=60)

        if test_control_fail:
            test_complete = self.wait_for_serial_output(ERROR_TEST_CONTROL_FAIL,
                                                        test_step=False,
                                                        timeout=10)

        else:
            self.wait_for_serial_output(SCRIPT_COMPLETE,
                                        timeout=90,
                                        error_condition=ERROR,
                                        test_step=False)

            test_complete = self.wait_for_serial_output(TEST_SAVE_AND_UPLOAD,
                                                        timeout=60,
                                                        test_step=True,
                                                        error_condition=ERROR_IMMUNO_PROCESSING)
        set_OHCT_position(1)
        self._turn_off_sample_leds()

        return test_complete

    def run_HbA1c_sequence_and_get_optical_values(self, positive=True, before_result_check=False):

        self._simulate_fluid_mov_in_all_channels_to_target_A_and_B()

        self.wait_for_serial_output(SPSC_COMMAND_ACCEPTED,
                                    timeout=120,
                                    error_condition=ERROR,
                                    test_step=True)

        if positive:
            self._turn_on_sample_leds()
        else:
            self._turn_on_low_sample_leds()

        self.wait_for_serial_output(QOS_OK_MESSAGE,
                                    test_step=True,
                                    timeout=60)

        output = self.wait_for_serial_output(RESULT_CHECK_OK_MESSAGE,
                                    test_step=True,
                                    timeout=60)

        self._simulate_fluid_mov_in_all_channels_to_target_c()

        self.wait_for_serial_output(PVREL_INDICATOR,
                                    test_step=True,
                                    timeout=160,
                                    error_condition=ERROR)

        self._simulate_fluid_return_for_all_channels(wait_for=DELAY_INDICATOR)

        self.wait_for_serial_output(SPSC_COMMAND_ACCEPTED,
                                    test_step=True,
                                    timeout=240,
                                    error_condition=ERROR)

        self.wait_for_serial_output(QOS_OK_MESSAGE,
                                    test_step=True,
                                    timeout=60)

        if before_result_check:
            self.wait_for_serial_output(SCRIPT_COMPLETE,
                                        timeout=30,
                                        test_step=False)
            if not output :
                return False, []
        else:
            output = self.wait_for_serial_output(SCRIPT_COMPLETE,
                                                 timeout=30,
                                                 test_step=False)

        optical_signal_params = self._get_optical_signal_params(output)

        test_complete = self.wait_for_serial_output(TEST_SAVE_AND_UPLOAD,
                                                    timeout=60,
                                                    test_step=True,
                                                    error_condition=ERROR_IMMUNO_PROCESSING)

        set_OHCT_position(1)
        self._turn_off_sample_leds()

        return test_complete, optical_signal_params

    def get_list_of_expected_displayed_result_assays(self):

        NOT_DISPLAYED = 0
        DISPLAYED = 1

        # Result indexes for each assay
        HCT_IDX = 1
        HBA1C_IFCC_RESULT_IDX = 2
        HBA1C_CHANNEL_2_RESULT_IDX = 3
        HBA1C_CHANNEL_3_RESULT_IDX = 4
        CONTROL_RESULT = 5
        HBA1C_NGSP_RESULT_IDX = 6

        return [NOT_DISPLAYED * HCT_IDX,
                NOT_DISPLAYED * HBA1C_IFCC_RESULT_IDX,
                NOT_DISPLAYED * HBA1C_CHANNEL_2_RESULT_IDX,
                NOT_DISPLAYED * HBA1C_CHANNEL_3_RESULT_IDX,
                NOT_DISPLAYED * CONTROL_RESULT,
                DISPLAYED * HBA1C_NGSP_RESULT_IDX,
                ]

    def get_list_of_expected_displayed_result_assays_nordics(self):

        NOT_DISPLAYED = 0
        DISPLAYED = 1

        # Result indexes for each assay
        HCT_IDX = 1
        HBA1C_CHANNEL_1_RESULT_IDX = 2
        HBA1C_CHANNEL_2_RESULT_IDX = 3
        HBA1C_CHANNEL_3_RESULT_IDX = 4
        CONTROL_RESULT = 5
        HBA1C_RESULT_IDX = 6

        return [NOT_DISPLAYED * HCT_IDX,
                DISPLAYED * HBA1C_CHANNEL_1_RESULT_IDX,
                NOT_DISPLAYED * HBA1C_CHANNEL_2_RESULT_IDX,
                NOT_DISPLAYED * HBA1C_CHANNEL_3_RESULT_IDX,
                NOT_DISPLAYED * CONTROL_RESULT,
                NOT_DISPLAYED * HBA1C_RESULT_IDX,
                ]

    def qc_setup_no_fluid_move_scheme1(self,
                               log_in=True,
                               home_screen=True,
                               scan_lot_file=True,
                               lot_number=QC_LEVEL_2_LOT_NUMBER_HBA1C_SCHEME1):

        if log_in:
            self.do_login_user()

        if home_screen:
            self._select_qc_test_from_home_screen()

        self._open_door_and_insert_strip(scan_lot_file=scan_lot_file)

        self._select_qc_level_and_qc_lot_number(lot_number=lot_number)

        self.self_check_before_HbA1c()

        self._add_sample_immuno()

        self._close_the_door()

    def qc_setup_HbA1c_scheme1(self,
                        log_in=True,
                        home_screen=True,
                        scan_lot_file=True,
                        lot_number=QC_LEVEL_2_LOT_NUMBER_HBA1C_SCHEME1,
                        ohct_filter=1,
                        expect_hct_fail=False):

        self.qc_setup_no_fluid_move_scheme1(log_in=log_in,
                                            home_screen=home_screen,
                                            scan_lot_file=scan_lot_file,
                                            lot_number=lot_number)

        self._perform_wet_ohct_measurements(ohct_filter)

    def qc_setup_no_fluid_move_scheme2(self,
                               log_in=True,
                               home_screen=True,
                               scan_lot_file=True,
                               lot_number=QC_LEVEL_2_LOT_NUMBER_HBA1C_SCHEME2):

        if log_in:
            self.do_login_user()

        if home_screen:
            self._select_qc_test_from_home_screen()

        self._open_door_and_insert_strip(scan_lot_file=scan_lot_file)

        self._select_qc_level_and_qc_lot_number(lot_number=lot_number)

        self.self_check_before_HbA1c()

        self._add_sample_immuno()

        self._close_the_door()


    def qc_setup_HbA1c_scheme2(self,
                        log_in=True,
                        home_screen=True,
                        scan_lot_file=True,
                        lot_number=QC_LEVEL_2_LOT_NUMBER_HBA1C_SCHEME2,
                        ohct_filter=1,
                        expect_hct_fail=False):

        self.qc_setup_no_fluid_move_scheme2(log_in=log_in,
                                            home_screen=home_screen,
                                            scan_lot_file=scan_lot_file,
                                            lot_number=lot_number)

        self._perform_wet_ohct_measurements(ohct_filter)

