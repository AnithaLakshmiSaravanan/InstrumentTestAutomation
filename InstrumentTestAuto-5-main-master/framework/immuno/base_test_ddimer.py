'''
Basic class to incorporate methods needed for the new assay tests.
Focusing on Immuno Assay - DDimer

Ref: 8256 0596a WIP03 Embedded Application APIs
Ref: S-RD-DOUT-00128 Immunoassay Workflow Definition Document
Ref: S-RD-DOUT-00141 D-dimer Assay Proc Spec.

Created on 30th of May

@author: TP, Dan Hagon
'''
from __future__ import absolute_import
from time import time

from framework.config.ui_strings import UI_STRINGS
from framework.test.nottest import nottest

from framework.assay_general.Audit_Log_Mes_File import AuditLogFile
from framework.assay_general.Audit_Log_List import AuditLogList
from framework.assay_general.constants import (TEST_SAVE_AND_UPLOAD, SCRIPT_COMPLETE, ERROR_INVALID_SAMPLE,
                                               ANIM_MIN_WAIT, DOOR_CLOSE_TIMEOUT,
                                               DCLOSE_TOL, LOT_FILE, AUDITLOG, SCRIPT_RUNNER_ERROR)
from framework.assay_general.Lot_File import LotFileFromDevice
from framework.assay_general.TR_List import TestResultList
from framework.assay_general.TR_File import TestResultFile
from framework.GPIO.gpio_constants import LED_PIN_RANGE
from framework.GPIO.servo_driver import set_OHCT_position
from framework.immuno.immuno_constants import (FMOV_ALL_BLADDERS_TARGET_TWO, FMOV_ALL_BLADDERS_TARGET_THREE,
                                               FMOV_ALL_BLADDERS_TARGET_FOUR, ERROR_LOTFILE_CAL_CURVE_OUT_OF_RANGE,
                                               FMIX_COMMAND_INDICATOR, SPSC_COMMAND_ACCEPTED, ERROR,
                                               ERROR_THRESHOLD_RANGE_SENSITIVITY_MAX_DIFF_EXCEEDED, FLUID_POSITION_2,
                                               FLUID_POSITION_3, FLUID_POSITION_4,
                                               FLUID_MOVEMENT_WAIT, FLUID_MOVEMENT_WAIT_DDIMER_ZONE_A, QOS_COMMAND,
                                               AOS_COMMAND, LED_AS_LOW_WHITE_VALUE_0,
                                               LED_AS_LOW_WHITE_VALUE_1, LED_AS_LOW_WHITE_VALUE_2,
                                               LED_AS_LOW_WHITE_VALUE_3,
                                               ASSAY_NR_2, ASSAY_NR_3,
                                               ERROR_THRESHOLD_HIGH_SENSITIVITY_MAX_DIFF_EXCEEDED,
                                               QC_LOW_LOT_NUMBER_DDIMER_SCHEME1, QC_LOW_LOT_NUMBER_DDIMER_SCHEME2)
from framework.immuno.base_test_immuno import BaseTestImmuno

ERROR_IMMUNO_PROCESSING = [
    ERROR_LOTFILE_CAL_CURVE_OUT_OF_RANGE,
    ERROR_INVALID_SAMPLE,
    ERROR_THRESHOLD_RANGE_SENSITIVITY_MAX_DIFF_EXCEEDED,
    ERROR_THRESHOLD_HIGH_SENSITIVITY_MAX_DIFF_EXCEEDED]

MINIMAL_PAUSE = 1.5


class BaseTestDDimer(BaseTestImmuno):


    @classmethod
    def setup_class(cls, nfc_tag='valid_ddimer_tag_1000243.txt', nfc_fail_hard=False):
        cls.generate_lcf_bin_files(file_path='ddimer_binaries/assay_processing_lcfs/Master_DDimer_1000243.lct')
        super(BaseTestDDimer, cls).setup_class(nfc_tag=nfc_tag, nfc_fail_hard=nfc_fail_hard)
        BaseTestDDimer.set_selftest_optical_bias()


    def _turn_on_low_sample_leds(self, value_0=LED_AS_LOW_WHITE_VALUE_0, value_1=LED_AS_LOW_WHITE_VALUE_1,
                                 value_2=LED_AS_LOW_WHITE_VALUE_2, value_3=LED_AS_LOW_WHITE_VALUE_3):
        # LEDs for channels 1, 2 and 3 as channel 0 is control solution.
        LOW_DROP = 2
        LED_VARYING_INTENSITY = [value_3, value_2, value_1, value_0]
        LED_VARYING_INTENSITY = [val - LOW_DROP for val in LED_VARYING_INTENSITY]
        for idx, led in enumerate(LED_PIN_RANGE):
            self.strip.write_pot(led, LED_VARYING_INTENSITY[idx])

            
    @nottest
    def _select_test_sample_type_ddimer(self, sample='Plasma'):
        self.wait_for_serial_output(UI_STRINGS.SELECT_SAMPLE_TYPE_SCREEN, test_step=True)
        if sample == 'Plasma':
            self.touch_ui_object(self.po.popups.select_plasma_ddimer)
        elif sample == 'Capillary':
            self.touch_ui_object(self.po.popups.select_capillary_ddimer)
        elif sample == 'Venous':
            self.touch_ui_object(self.po.popups.select_venous_ddimer)

        self.sleep(ANIM_MIN_WAIT)
        self.touch_ui_object(self.po.popups.confirm_button)

    # Specific command for ddimer as increase to min fill timeout means failure if 3s fluid movement wait
    def _simulate_fluid_mov_in_channels_to_target_A_ddimer(self):

        self.wait_for_serial_output(
            FMOV_ALL_BLADDERS_TARGET_TWO,
            timeout=120,
            test_step=True)

        # Short delay before sending fluid movement signal
        self.sleep(FLUID_MOVEMENT_WAIT_DDIMER_ZONE_A)

        # Simulate movement to target position two - Fluid is at first contact.
        self._move_fluid_in_all_channels_to_position(FLUID_POSITION_2)

    def _simulate_fluid_mov_in_channels_to_target_C(self):
        
        self.wait_for_serial_output(
            FMIX_COMMAND_INDICATOR,
            timeout=120,
            test_step=True)

        self.wait_for_serial_output(
            FMOV_ALL_BLADDERS_TARGET_FOUR,
            timeout=50,
            test_step=True)
        
        # Short delay before sending fluid movement signal
        self.sleep(FLUID_MOVEMENT_WAIT)
        
        # Simulate movement to target position three - FLuid is at third contact.
        self._move_fluid_in_all_channels_to_position(FLUID_POSITION_4)
        
    
    def _simulate_fluid_mov_in_channels_to_target_A_and_B(self, timeout=50):

        self.wait_for_serial_output(
            FMOV_ALL_BLADDERS_TARGET_TWO,
            timeout=timeout,
            test_step=True)
        
        # Short delay before sending fluid movement signal
        # Min fill timeout for Zone A increased in R7 to 4.196s
        self.sleep(FLUID_MOVEMENT_WAIT_DDIMER_ZONE_A)

        # Simulate movement to target position two - Fluid is at first contact.
        self._move_fluid_in_all_channels_to_position(FLUID_POSITION_2)
        
        self.wait_for_serial_output(
            FMOV_ALL_BLADDERS_TARGET_THREE,
            timeout=timeout,
            test_step=True)
        
        # Short delay before sending fluid movement signal
        self.sleep(FLUID_MOVEMENT_WAIT)

        # Simulate movement to target position two - Fluid is at first contact.
        self._move_fluid_in_all_channels_to_position(FLUID_POSITION_3)


    def _simulate_fluid_mov_in_channels_to_target_B_and_C(self):

        self.wait_for_serial_output(
            FMOV_ALL_BLADDERS_TARGET_THREE,
            timeout=50,
            test_step=True)
        
        # Short delay before sending fluid movement signal
        self.sleep(FLUID_MOVEMENT_WAIT)

        # Simulate movement to target position three - FLuid is at second contact.
        self._move_fluid_in_all_channels_to_position(FLUID_POSITION_3)

        self.wait_for_serial_output(
            FMIX_COMMAND_INDICATOR,
            timeout=120,
            test_step=True)

        self.wait_for_serial_output(
            FMOV_ALL_BLADDERS_TARGET_FOUR,
            timeout=50,
            test_step=True)
        
        # Short delay before sending fluid movement signal
        self.sleep(FLUID_MOVEMENT_WAIT)

        # Simulate movement to target position three - FLuid is at third contact.
        self._move_fluid_in_all_channels_to_position(FLUID_POSITION_4)
        

    def _clear_fluid_mov_in_channels_from_target_B_and_C(self):
        
        self.wait_for_serial_output(
            FMOV_ALL_BLADDERS_TARGET_THREE,
            timeout=120,
            test_step=True)
        
        self._clear_fluid_in_all_channels_to_position(FLUID_POSITION_4)
        
        self.sleep(MINIMAL_PAUSE)
        
        self._clear_fluid_in_all_channels_to_position(FLUID_POSITION_3)
        
        self.sleep(MINIMAL_PAUSE)
        
        self._move_fluid_in_all_channels_to_position(FLUID_POSITION_3)
        
        
    def self_check_before_ddimer(self):
        # wait for heating complete
        self._wait_for_heating_complete()
        
        self._simulate_bladder_movements()

        self._wait_for_head_homed_ack()

        self._turn_off_leds()

        self._wait_for_add_sample_indication()



    def run_ddimer_sequence(self):

        self.wait_for_serial_output(SPSC_COMMAND_ACCEPTED,
                                    timeout=240,
                                    error_condition=SCRIPT_RUNNER_ERROR)
        
        self._turn_on_low_sample_leds()
        
        self.wait_for_serial_output(QOS_COMMAND,
                                    test_step=False,
                                    timeout=60)
        
        self._simulate_fluid_mov_in_channels_to_target_C()

        # Turn on LEDs for wet spatial spectrometer scan.
        self.wait_for_serial_output(SPSC_COMMAND_ACCEPTED,
                                    timeout=240,
                                    error_condition=SCRIPT_RUNNER_ERROR)
        
        self._turn_on_sample_leds()

        self.wait_for_serial_output(QOS_COMMAND,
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


    def run_ddimer_sequence_and_get_optical_values(self):
        
        self.wait_for_serial_output(SPSC_COMMAND_ACCEPTED,
                                    timeout=240,
                                    error_condition=ERROR)
        
        self._turn_on_low_sample_leds()
        
        self.wait_for_serial_output(QOS_COMMAND,
                                    test_step=False,
                                    timeout=60)
        
        self._simulate_fluid_mov_in_channels_to_target_C()

        # Turn on LEDs for wet spatial spectrometer scan.
        self.wait_for_serial_output(SPSC_COMMAND_ACCEPTED,
                                    timeout=240,
                                    error_condition=ERROR)

        self._turn_on_sample_leds()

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
                                                    timeout = 60,
                                                    test_step = False,
                                                    error_condition = ERROR_IMMUNO_PROCESSING)
        
        set_OHCT_position(1)
        self._turn_off_sample_leds()

        return test_complete, optical_signal_params


    def run_ddimer_sequence_with_varying_leds(self, led_varying_intensity):

        self.wait_for_serial_output(SPSC_COMMAND_ACCEPTED,
                                    timeout=240,
                                    error_condition=ERROR)
        
        self._turn_on_low_sample_leds()
        
        self.wait_for_serial_output(QOS_COMMAND,
                                    test_step=False,
                                    timeout=60)
        
        self._simulate_fluid_mov_in_channels_to_target_C()

        # Turn on LEDs for wet spatial spectrometer scan.
        self.wait_for_serial_output(SPSC_COMMAND_ACCEPTED,
                                    timeout=240,
                                    error_condition=ERROR)
        
        self._turn_on_varying_intensity_sample_leds(led_varying_intensity)

        self.wait_for_serial_output(QOS_COMMAND,
                                    test_step=False,
                                    timeout=60)

        test_complete = self.wait_for_serial_output(SCRIPT_COMPLETE,
                                                    timeout=90)
        
        return test_complete


    def qc_setup_no_fluid_move_scheme1(self,
                               log_in=True,
                               home_screen=True,
                               scan_lot_file=True,
                               lot_number=QC_LOW_LOT_NUMBER_DDIMER_SCHEME1):

        if log_in:
            self.do_login_user()

        if home_screen:
            self._select_qc_test_from_home_screen()

        self._open_door_and_insert_strip(scan_lot_file=scan_lot_file)

        self._turn_on_sample_leds()

        self._select_qc_level_and_qc_lot_number(lot_number=lot_number)

        self.self_check_before_ddimer()

        self._add_sample_immuno()

        self._close_the_door()


    def qc_setup_no_fluid_move_scheme2(self,
                                       log_in=True,
                                       home_screen=True,
                                       scan_lot_file=True,
                                       lot_number=QC_LOW_LOT_NUMBER_DDIMER_SCHEME2):

        if log_in:
            self.do_login_user()

        if home_screen:
            self._select_qc_test_from_home_screen()

        self._open_door_and_insert_strip(scan_lot_file=scan_lot_file)

        self._turn_on_sample_leds()

        self._select_qc_level_and_qc_lot_number(lot_number=lot_number)

        self.self_check_before_ddimer()

        self._add_sample_immuno()

        self._close_the_door()
        
        
    def qc_setup_ddimer_scheme1(self,
                        log_in=True,
                        home_screen=True,
                        scan_lot_file=True,
                        lot_number=QC_LOW_LOT_NUMBER_DDIMER_SCHEME1,
                        ohct_filter=1,
                        expect_hct_fail=False):

        self.qc_setup_no_fluid_move_scheme1(log_in=log_in,
                                            home_screen=home_screen,
                                            scan_lot_file=scan_lot_file,
                                            lot_number=lot_number)
        
        self._perform_wet_ohct_measurements(ohct_filter)
        
        if not expect_hct_fail:
            self._simulate_fluid_mov_in_channels_to_target_A_and_B()


    def qc_setup_ddimer_scheme2(self,
                                log_in=True,
                                home_screen=True,
                                scan_lot_file=True,
                                lot_number=QC_LOW_LOT_NUMBER_DDIMER_SCHEME2,
                                ohct_filter=1,
                                expect_hct_fail=False):

        self.qc_setup_no_fluid_move_scheme2(log_in=log_in,
                                            home_screen=home_screen,
                                            scan_lot_file=scan_lot_file,
                                            lot_number=lot_number)

        self._perform_wet_ohct_measurements(ohct_filter)

        if not expect_hct_fail:
            self._simulate_fluid_mov_in_channels_to_target_A_and_B()


    def ddimer_setup_with_patient_user_setup(self,
                                          log_in=True,
                                          home_screen=True,
                                          scan_lot_file=True,
                                          patient_id=None,
                                          first_name=None,
                                          last_name=None,
                                          sample='Plasma'):

        if log_in:
            self.do_login_user()

        self.sleep(MINIMAL_PAUSE)
        if home_screen:
            self._select_patient_test_from_home_screen()

        self._add_patient_details(patient_id, first_name, last_name)

        self._open_door_and_insert_strip(scan_lot_file=scan_lot_file)

        if sample is not None:
            self._select_test_sample_type_ddimer(sample)


    def ddimer_setup_with_patient_details_no_fluid_move(self,
                                                        log_in=True,
                                                        home_screen=True,
                                                        scan_lot_file=True,
                                                        patient_id=None,
                                                        first_name=None,
                                                        last_name=None,
                                                        sample='Plasma',
                                                        skip_door_close=False):

        self.ddimer_setup_with_patient_user_setup(log_in, home_screen, scan_lot_file,
                                                  patient_id, first_name, last_name,
                                                  sample)

        time_before_strip_prep = time()

        self.self_check_before_ddimer()


        time_before_add_sample = time()

        self._add_sample_immuno()

        is_within_timeout_tolerance = False

        if skip_door_close:

            time_difference = self.get_response_time_for_dclose_timeout()

            self.logging.info('Timeout is: {}'.format(time_difference))

            # DDAP-023: The Instrument shall abort the test if door closure is not detected within 15 second.
            if DOOR_CLOSE_TIMEOUT - DCLOSE_TOL < float(time_difference) < DOOR_CLOSE_TIMEOUT + DCLOSE_TOL:
                is_within_timeout_tolerance = True
        else:
            self._close_the_door()

        return (is_within_timeout_tolerance, [time_before_strip_prep, time_before_add_sample])
        

    def ddimer_setup_with_patient_details(self,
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

        is_within_timeout_tolerance, time_stamps = self.ddimer_setup_with_patient_details_no_fluid_move(log_in=log_in,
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
                self._simulate_fluid_mov_in_channels_to_target_A_and_B()

        return is_within_timeout_tolerance, time_stamps
        

    def ddimer_setup_no_patient_details(self, log_in=True,
                                        home_screen=True,
                                        scan_lot_file=True,
                                        sample='Plasma',
                                        ohct_filter=1,
                                        expect_hct_fail=False):

        is_within_timeout_tolerance, time_stamps= self.ddimer_setup_with_patient_details(log_in=log_in,
                                                                                          home_screen=home_screen,
                                                                                          scan_lot_file=scan_lot_file,
                                                                                          sample=sample,
                                                                                          ohct_filter=ohct_filter,
                                                                                          expect_hct_fail=expect_hct_fail)

        return is_within_timeout_tolerance, time_stamps


    def get_final_ddimer_result_from_TR(self):
        ''' Print the latest test result for this run and the final result.
        '''
        
        tr_list = TestResultList().get_list_of_results()
        tr_list.sort(reverse=True)
        test_result_set = tr_list[0]

        tr_file = TestResultFile(test_result_set)
        
        final_result = tr_file.result_x_raw_value(block_number=2)
        final_result = round(final_result, 3)
        
        self.logging.info('DDimer Final Result: {}'.format(final_result))
        
        return final_result
    
    
    def get_calibrated_ddimer_assay_values(self):
        """ Get list of auditlog files and use the latest one.
            :return: calibrated ddimer assay value
        """
        
        auditlog_list = AuditLogList().get_list_of_results()
        auditlog_list.sort(reverse=True)
        latest_auditlog = auditlog_list[0]
        
        mes_file = AuditLogFile(AUDITLOG, latest_auditlog)
        
        assay_params_2 = self._get_assay_calibration_values(mes_file, ASSAY_NR_2)
        assay_params_3 = self._get_assay_calibration_values(mes_file, ASSAY_NR_3)
        
        cal_value_assay_2 = self._return_calculated_assay_calibration(assay_params_2, ASSAY_NR_2)
        cal_value_assay_3 = self._return_calculated_assay_calibration(assay_params_3, ASSAY_NR_3)
        
        return [cal_value_assay_2, cal_value_assay_3]


    def get_compensated_ddimer_assay_values(self):
        """ Get list of auditlog files and use the latest one.
            :return: compensated ddimer assay value
        """
        
        auditlog_list = AuditLogList().get_list_of_results()
        auditlog_list.sort(reverse=True)
        latest_auditlog = auditlog_list[0]
        
        mes_file = AuditLogFile(AUDITLOG, latest_auditlog)
        
        assay_comp_results_2 = mes_file.get_assay_compensation_results(ASSAY_NR_2)
        assay_comp_results_3 = mes_file.get_assay_compensation_results(ASSAY_NR_3)
        
        comp_value_assay_2 = assay_comp_results_2[2]
        comp_value_assay_3 = assay_comp_results_3[2]
        
        self.logging.info('Compensated value from test: {} for assay {}'
                                      .format(comp_value_assay_2, ASSAY_NR_2))
        self.logging.info('Compensated value from test: {} for assay {}'
                                      .format(comp_value_assay_3, ASSAY_NR_3))
        
        return [comp_value_assay_2, comp_value_assay_3]

        
    def get_quant_thresh_block_values(self):
        """Open lot file and read out thresholding range parameters.
        """
        lf = LotFileFromDevice()
        lf.read_lot_file(wrapped_command="file lfopen {}".format(LOT_FILE))
        quant_thresh_block_values = lf.get_result_quant_thresh_block_values(result_index="3")
        
        self.logging.info('Quantitative Thresholding Block values: {}'.format(quant_thresh_block_values))
        
        return quant_thresh_block_values
    
    
    def verify_quant_thresholding_error_code_from_TR(self):
        ''' Print the latest test result for this run and the final result.
        '''
        
        tr_list = TestResultList().get_list_of_results()
        tr_list.sort(reverse=True)
        test_result_set = tr_list[0]

        tr_file = TestResultFile(test_result_set)
        
        error_code = tr_file.result_x_error_code(block_number=2)
        
        self.logging.info(error_code)
        
        return error_code
