
"""
Created on 12 Jul 2018

@author: jgf
"""

from __future__ import absolute_import
import re
from framework.assay_general.base_test_general import BaseTestGeneral
from framework.GPIO.servo_driver import set_OHCT_position
from framework.GPIO.gpio_constants import LED_LOOKUP
from framework.config.ui_strings import UI_STRINGS
from framework.page_objects.quality_control import qc_level_2

from framework.inr.inr_constants import (LED_AS_WHITE_VALUE, LED_AS_OFF_VALUE, RUN_INR_INDICATOR,
                                         REALTIME_CLOT, REALTIME_CT_NOT_FOUND, INR_LED_INTENSITY_SHIFT,
                                         FMOV_BLADDER_ONE_TARGET_THREE, ERROR_PT_CLOT_SPIKE_FOUND, LED_INITIAL_DROP)

# GENERAL CONSTANTS
from framework.assay_general.constants import (ANIM_MIN_WAIT, FLUID_MOVE_WAIT, FMOV_COMMAND_ACCEPTED,
                                               TEST_SAVE_AND_UPLOAD, SPECTRO_SCAN_CHANNEL, HEAD_HOMED_ACK,
                                               ERROR_INVALID_SAMPLE, REVIEW_STATE, ERROR_BREACH)
from time import time

BLOOD_IN_CHANNEL_VALUE = 23
MINIMAL_PAUSE = 1.5
KEY_PRESS_WAIT = ANIM_MIN_WAIT/3
# <100> <7-digit lot number> <00> <3-digit test type> <1 digit QC level>.
QC_LOW_LOT_NUMBER = "1001000243000022"
SPIKE_LOG_REPORT = re.compile(r"^.*Erroneous amplitude spike during clot detection:\s*(\d+\.?\d*)\s*>\s*(\d+\.?\d*)\s*\|\s*(\d+\.?\d*)\s*$")



class BaseTestInr(BaseTestGeneral):

    def setup(self):
        super(BaseTestInr, self).setup()
        self.patient_id = None
        self.first_name = None
        self.last_name = None
        self.spike_found = False
        self.spike_value = 0.0
        self.spike_max_limit = 0.0
        self.spike_mean_limit = 0.0


    @classmethod
    def setup_class(cls, nfc_tag='valid_inr_tag_1000243.txt', nfc_fail_hard=False, **kwargs):
        cls.generate_lcf_bin_files(file_path='inr_binaries/assay_processing_lcfs/Master_INR_1000243.lct')
        super(BaseTestInr, cls).setup_class(nfc_tag=nfc_tag, nfc_fail_hard=nfc_fail_hard, assay='inr', **kwargs)

    
    
    def _set_and_clear_bladder_down(self, channels,
                                    set_flag=True, clear_flag=True, test_step=False,
                                    bladder_down_delay=4.0, bladder_up_delay=4.0):
        #There is only 1 channel on an INR strip
        lb = ""
        
        if 0 in channels:
            lb = super(BaseTestInr, self)._set_and_clear_bladder_down([0], set_flag, clear_flag, test_step,
                                                                      bladder_down_delay, bladder_up_delay)
        return lb
    
    
    def _handle_pv_cmd(self, channels):
        #There is only 1 channel on an INR strip
        lb = ""
        
        if 0 in channels:
            lb = super(BaseTestInr, self)._handle_pv_cmd([0])
        
        return lb
    
    
    def _turn_on_led_for_edge_detect(self, value=LED_AS_WHITE_VALUE):
        self.strip.write_pot(LED_LOOKUP["LED_0"], value)


    def _turn_off_led_after_edge_detect(self):
        self.strip.write_pot(LED_LOOKUP["LED_0"], LED_AS_OFF_VALUE)


    def _move_fluid_to_position_1(self):
        self.strip.fluid_position_1_chan_1()

        self.wait_for_serial_output(
            FMOV_COMMAND_ACCEPTED,
            timeout=15,
            test_step=True)


    def _move_fluid_to_position_2(self):
        self.sleep(FLUID_MOVE_WAIT)

        self.strip.write_pot(LED_LOOKUP["LED_0"], BLOOD_IN_CHANNEL_VALUE)

        self.wait_for_serial_output(
            RUN_INR_INDICATOR,
            timeout=30,
            test_step=True,
            wrapped_command=self.strip.fluid_position_2_chan_1
        )
        

    def _wait_for_fluid_move_indication(self):
        # This is the 1st mov after sample applied
        self.wait_for_serial_output(
            FMOV_BLADDER_ONE_TARGET_THREE,
            timeout=5,
            test_step=True,
        )
    
    
    def extract_spike_details(self,raw_result):
        raw_lines = raw_result.split("\n")
        for line in raw_lines:
            m = SPIKE_LOG_REPORT.match(line)
            if m:
                self.logging.info("TClot Magnitude found: {}, Max Limit: {}, 2x Mean: {}".format(m.group(1),
                                                                                                 m.group(2),
                                                                                                 m.group(3)))
                return float(m.group(1)), float(m.group(2)), float(m.group(3))
        
        self.logging.warning("SPIKE Detected but values not found!")
        return 0.0, 0.0, 0.0
    
    
    def run_inr_sequence_with_ohct(self, digipot_values, inr_set, ohct_filter,
                                   trigger_breach=False, expect_spike=False, output_spdg=False):
        verdict = self.run_inr_sequence(digipot_values, inr_set, ohct_filter,
                                        trigger_breach)
        
        
        if self.spike_found and not expect_spike:
            assert self.wait_for_serial_output(UI_STRINGS.ERROR_TEST_OPERATION_GUI, timeout=70), 'GUI ERROR not detected'
            
            _, spdg_data = self.get_spdg()
            if output_spdg:
                self._output_spdg_data(spdg_data)
            
            if (self.spike_value > 0.0 and
                self.spike_value <= min([self.spike_max_limit, self.spike_mean_limit * 1.25])):
                # Ignore this Spike, it was reasonably within bounds due to the LED simulation
                verdict = True
                
            self.clear_test_operational_error()
        
        return verdict


    def run_inr_sequence(self,
                         digipot_values,
                         inr_set,
                         ohct_filter=3,
                         trigger_breach=False):
        """Run the INR simulated clot reaction on the instrumented strip

            :param list digipot_values: values to set led luminance
            :param list inr_set: list of intervals for each loop
            :param int ohct_filter: filter to use
            :param bool trigger_breach: trigger a breach if True

            :return bool valid_read: INR result generated successfully
        """
        self.spike_found=False

        clot_time_check = {"valid":False, "CT":False, "AQUIS":False, "spike":False}
        inr_check = {"valid":False, "INR":False}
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

                if ERROR_PT_CLOT_SPIKE_FOUND in raw_result:
                    self.logging.info('Error spike found')
                    clot_time_check["spike"] = True
                    self.spike_found = True
                    (self.spike_value, self.spike_max_limit,
                     self.spike_mean_limit) = self.extract_spike_details(raw_result)
                    break_loop = True
                    
                if REALTIME_CT_NOT_FOUND in raw_result:
                    msg = '{} found'.format(REALTIME_CT_NOT_FOUND)
                    self.logging.info(msg)
                    break_loop = True

                elif REALTIME_CLOT in raw_result:
                    msg = '{} found'.format(REALTIME_CLOT)
                    self.logging.info(msg)
                    clot_time_check["CT"] = True

                if SPECTRO_SCAN_CHANNEL in raw_result:
                    msg = '{} found'.format(SPECTRO_SCAN_CHANNEL)
                    self.logging.info(msg)
                    clot_time_check["AQUIS"] = True

                if clot_time_check["CT"] and clot_time_check["AQUIS"] and not clot_time_check["spike"]:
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
        
        for indx, val in enumerate(digipot_values):

            loop_time = inr_set[indx]
            msg = 'Sleep for {!s}s'.format(loop_time)
            self.logging.info(msg)
            last_buffer = self.sleep(loop_time)
            write_val = int(val) + intensity_shift
            msg = 'Set L.E.D. output to {!s}'.format(write_val)
            self.logging.info(msg)
            self.strip.write_pot(LED_LOOKUP["LED_0"], write_val)

            break_loop, clot_time_check = check_for_CT_Result(clot_time_check, last_buffer)
            last_buffer = ''

            if break_loop:
                break

        if not clot_time_check["valid"]:
            last_buffer = self.sleep(0.5)
            _b, clot_time_check = check_for_CT_Result(clot_time_check, last_buffer)

        if clot_time_check["valid"]:
            
            inr_check = check_for_INR_Result(inr_check)
        else:
            self.logging.info('ERROR: CLOT TIME NOT FOUND')
            return clot_time_check["valid"]


        msg = 'GOT A VALID INR READ=: {}'.format(inr_check["valid"])
        self.logging.info(msg)
        
        if trigger_breach:
        
            cmd = self.strip.clear_fluid_position_2_channel_1()
            self.wait_for_serial_output('XMSG_SCRIPT_COMPLETE', timeout = 30, error_condition = ERROR_BREACH, wrapped_command = cmd)

        
        return inr_check["valid"]


    def inr_setup_with_patient_user_setup(self,
                                          log_in=True,
                                          home_screen=True,
                                          scan_lot_file=True,
                                          patient_id=None,
                                          first_name=None,
                                          last_name=None,
                                          use_plasma=False):

        # Log in
        if log_in:
            self.do_login_user()

        # Select test
        if home_screen:
            self._select_patient_test_from_home_screen()

        # Add No patient details
        self._add_patient_details(patient_id, first_name, last_name)

        self._open_door_and_insert_strip(scan_lot_file=scan_lot_file)

        self._turn_on_led_for_edge_detect()

        # select sample type
        self._select_test_sample_type(use_plasma)


    def inr_setup_with_patient_details_no_fluid_move(self,
                                                     log_in=True,
                                                     home_screen=True,
                                                     scan_lot_file=True,
                                                     patient_id=None,
                                                     first_name=None,
                                                     last_name=None,
                                                     use_plasma=False,
                                                     initial_drop=True):

        self.inr_setup_with_patient_user_setup(log_in, home_screen, scan_lot_file,
                                               patient_id, first_name, last_name,
                                               use_plasma)

        time_before_strip_prep = time()

        self.self_check_before_inr()

        time_before_add_sample = time()
        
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


        return [time_before_strip_prep, time_before_add_sample]


    def self_check_before_inr(self):

        # wait for heating complete
        self._wait_for_heating_complete()

        self.simulate_strip_movements_until_log_event(HEAD_HOMED_ACK, 90, test_step=True)

        self._wait_for_edge_detect()

        self._turn_off_led_after_edge_detect()

        self._wait_for_add_sample_indication()


    def inr_setup_with_patient_details(self,
                                       log_in=True,
                                       home_screen=True,
                                       scan_lot_file=True,
                                       patient_id=None,
                                       first_name=None,
                                       last_name=None,
                                       use_plasma=False,
                                       initial_drop=True):

        assay_run_times = self.inr_setup_with_patient_details_no_fluid_move(log_in=log_in,
                                                          home_screen=home_screen,
                                                          scan_lot_file=scan_lot_file,
                                                          patient_id=patient_id,
                                                          first_name=first_name,
                                                          last_name=last_name,
                                                          use_plasma=use_plasma,
                                                          initial_drop=initial_drop)

        # This is the 2nd mov after fluid is already at pos 1
        self._move_fluid_to_position_2()
        return assay_run_times


    def inr_setup_with_patient_no_login(self,
                                        patient_id=None,
                                        first_name=None,
                                        last_name=None):
        self.inr_setup_with_patient_details(log_in=False, scan_lot_file=True,
                                            patient_id=patient_id, first_name=first_name,
                                            last_name=last_name)


    def inr_setup_with_patient_plasma_no_login(self,
                                               patient_id=None,
                                               first_name=None,
                                               last_name=None):
        self.inr_setup_with_patient_details(log_in=False, scan_lot_file=True,
                                            patient_id=patient_id, first_name=first_name,
                                            last_name=last_name, use_plasma=True)


    def inr_setup_no_patient_plasma(self, log_in=True,
                                    home_screen=True,
                                    scan_lot_file=True,
                                    use_plasma=True):

        assay_run_times = self.inr_setup_with_patient_details(log_in=log_in,
                                            home_screen=home_screen,
                                            scan_lot_file=scan_lot_file,
                                            use_plasma=use_plasma)

        return assay_run_times


    def inr_setup_with_patient_no_login_lotfile_not_deleted(self,
                                                            patient_id=None,
                                                            first_name=None,
                                                            last_name=None):
        self.inr_setup_with_patient_details(log_in=False, scan_lot_file=False,
                                            patient_id=patient_id, first_name=first_name,
                                            last_name=last_name)


    def inr_setup_no_patient(self, log_in=True,
                             home_screen=True,
                             scan_lot_file=True,
                             initial_drop=True):
        assay_run_times = self.inr_setup_with_patient_details(log_in=log_in,
                                            home_screen=home_screen,
                                            scan_lot_file=scan_lot_file,
                                            initial_drop=initial_drop)

        return assay_run_times
        

    def inr_setup_no_patient_no_fuild_move(self, log_in=True,
                                           home_screen=True,
                                           scan_lot_file=True):
        self.inr_setup_with_patient_details_no_fluid_move(log_in=log_in,
                                                          home_screen=home_screen,
                                                          scan_lot_file=scan_lot_file)


    def inr_setup_no_patient_no_login(self):
        self.inr_setup_with_patient_details(log_in=False, scan_lot_file=True)


    def inr_setup_no_patient_lotfile_not_deleted(self):
        self.inr_setup_with_patient_details(log_in=True, scan_lot_file=False)


    def inr_setup_no_patient_no_login_lotfile_not_deleted(self):
        self.inr_setup_with_patient_details(log_in=False, scan_lot_file=False)


    def qc_setup(self,
                 log_in=True,
                 home_screen=True,
                 scan_lot_file=True,
                 qc_level=qc_level_2,
                 lot_number=QC_LOW_LOT_NUMBER):
        # Log in
        if log_in:
            self.do_login_user()

        # Select Quality Control Test from Home Sceen
        if home_screen:
            self._select_qc_test_from_home_screen()

        self._open_door_and_insert_strip(scan_lot_file=scan_lot_file)

        self._turn_on_led_for_edge_detect()

        # Selecting the Level for Quality Control Test
        # Adding corresponding QC Lot Number
        self._select_qc_level_and_qc_lot_number(
            qc_level=qc_level,
            lot_number=lot_number)

        self.self_check_before_inr()
        self.sleep(ANIM_MIN_WAIT)

        self._add_sample()

        self._close_the_door()

        self._wait_for_spectro_scan_indication()
        
        self._turn_on_led_for_edge_detect(LED_INITIAL_DROP)

        self.sleep(0.4)
        
        self._wait_for_fluid_move_indication()

        self._move_fluid_to_position_1()

        # This is the 2nd mov after fluid is already at pos 1
        self._move_fluid_to_position_2()
        
        
    def complete_to_end_after_corrupted_data(self):
        
        self.sleep(ANIM_MIN_WAIT)
        # This is unspecific, but will cover many errors for now
        self._clear_3line_error()
        
        self.sleep(ANIM_MIN_WAIT)
        self._wait_for_home_screen()
