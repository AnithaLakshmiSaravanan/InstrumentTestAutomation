'''
Created on 4th April

@author: TP

'''

from __future__ import absolute_import
from framework.inr.calculations import BaseTestCalculations

from framework.inr.inr_constants import (DIGIPOT_VALUES, LOWER_INR_TIMES, POINT_ONE_STDD,
                                         POINT_TWO_STDD, THRESHOLD_BASELINE,
                                         POINT_TWO_SLOPE, THRESHOLD_SLOPE, LED_INITIAL_DROP)

from framework.assay_general.constants import ANIM_MIN_WAIT, WHOLE_BLOOD_FILTER


class TestAlgorithmChanges(BaseTestCalculations):
    

    def inr_setup_no_patient_ctsc_and_stdd_command_called(self, log_in=True,
                                                          home_screen=True,
                                                          scan_lot_file=True,
                                                          patient_id=None,
                                                          first_name=None,
                                                          last_name=None,
                                                          use_plasma=False,
                                                          initial_drop=True):
        
        self.inr_setup_with_patient_user_setup(log_in=log_in,
                                               home_screen=home_screen,
                                               scan_lot_file=scan_lot_file,
                                               patient_id=patient_id,
                                               first_name=first_name,
                                               last_name=last_name,
                                               use_plasma=use_plasma)

        self.self_check_before_inr()

        # Make sure LED is off before adding sample.
        self._turn_off_led_after_edge_detect()
        
        assert self.calc_inr_stdd(POINT_ONE_STDD, POINT_TWO_STDD, THRESHOLD_BASELINE), 'CALCULATE STDD COMMAND FAILED'
        
        #This line will cause the INR to fail if slope check fails - POC#6796
        #assert self.clot_time_slope_check(THRESHOLD_SLOPE, POINT_TWO_SLOPE), 'CTSC COMMAND FAILED'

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
        
        # This is the 2nd mov after fluid is already at pos 1
        self._move_fluid_to_position_2()
    
    
    def test_INR_assay_algorithm_changes(self):
        '''INR Simulated Smoke Test, Verifying STDD on baseline calculations
        and clot time slope check calculations when the commands are called
        before starting an INR test with set parameters.
        
        This test steps through the INR process to the point of getting 
        a result on screen and verifies if the calculations of the clot time and INR are correct

        The Test requires an instrumented device and strip.

        The strip detect sample detect and fluid detect points are controlled
        via the Pi breakout, the Strip used has a scanned image of the strip
        for edge detect and a barcode for the read.

        The UI is driven via the console touch command.
        
        The tests sets parameters for the calc_inr_stdd
        and CTSC commands before running a normal INR 
        sequence until the point of getting a valid
        clot time and INR Result on screen.
         
        The calculations of clot time, INR, STDD on baseline
        and clot time slope check are then verified using
        spectra data from the buffer.

        .. note:: This test does not validate the actual result it merely
                  registers that a result was returned.

        '''
        
        self.logging.info(
            '*** Test Start: Verifying INR algorithm changes.')
        
        self.sleep(ANIM_MIN_WAIT)
       
        self.inr_setup_no_patient_ctsc_and_stdd_command_called()

        verdict = self.run_inr_sequence_with_ohct(
            DIGIPOT_VALUES, LOWER_INR_TIMES, WHOLE_BLOOD_FILTER)
        
        self.complete_to_end()

        assert verdict, 'INR failed to generate result'

        self.sleep(ANIM_MIN_WAIT)
        
        result = self.verify_calculations(point_one_stdd=POINT_ONE_STDD,
                                          point_two_stdd=POINT_TWO_STDD,
                                          threshold_stdd=THRESHOLD_BASELINE,
                                          point_two_slope=POINT_TWO_SLOPE,
                                          threshold_slope=THRESHOLD_SLOPE,
                                          verify_changes=True)
        
        assert result, 'VERIFYING INR ALGORITHM CHANGES FAIL'
        
        self.logging.info(
            '*** Test Complete: Verifying INR algorithm changes.')
