'''
Created on 4th April

@author: TP

'''

from __future__ import absolute_import
from framework.inr.base_test_inr import BaseTestInr

from framework.inr.inr_constants import (DIGIPOT_VALUES, LOWER_INR_TIMES,
                                         POINT_ONE_STDD, POINT_TWO_STDD,
                                         THRESHOLD_BASELINE, THRESHOLD_BASELINE_LOW, LED_INITIAL_DROP)
from framework.assay_general.constants import ANIM_MIN_WAIT, WHOLE_BLOOD_FILTER

ERROR_STDD_ON_BASELINE_FAILED = 'ErrorCode=2417 (ERROR_STDD_ON_BASELINE_FAILED)'


class TestSTDDError(BaseTestInr):
    
    @classmethod
    def setup_class(cls):
        pass  # The normal setup procedure will be performed for every test
    
    @classmethod
    def teardown_class(cls):
        pass  # the normal teardown procedure will be performed for every test
    
    
    def setup(self):
        '''run at the start of every test'''
        super(TestSTDDError, self).setup_class()
        super(TestSTDDError, self).setup()


    def teardown(self):
        '''run at the end of every test'''
        super(TestSTDDError, self).teardown_class()
        
    
    def inr_setup_no_patient_stdd_command_called(self, log_in=True,
                                                 home_screen=True,
                                                 scan_lot_file=True,
                                                 patient_id=None,
                                                 first_name=None,
                                                 last_name=None,
                                                 use_plasma=False,
                                                 initial_drop=True,
                                                 point_one=None,
                                                 point_two=None,
                                                 threshold=None):
        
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
        
        assert self.calc_inr_stdd(point_one, point_two, threshold), 'CALCULATE STDD COMMAND FAILED'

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
        

    def test_INR_assay_stdd_calculations_verifications_error(self):
        '''INR Simulated Smoke Test, Verifying STDD on baseline calculations
        This test steps through the INR process to the point of getting 
        an invalid INR result because of ERROR in calculating stdd on baseline.

        The Test requires an instrumented device and strip.

        The strip detect sample detect and fluid detect points are controlled
        via the Pi breakout, the Strip used has a scanned image of the strip
        for edge detect and a barcode for the read.

        The UI is driven via the console touch command.
        
        The tests sets parameters for the calc_inr_stdd
        before running a normal INR sequence until the 
        point of getting a valid clot time and INR Result.
        
        The test checks ERROR STATUS for calc_inr_stdd command
        when STDD is ABOVE the indicated threshold.
        
        Then the test is aborted after reporting ERROR 2417.

        .. note:: This test does not validate the actual result it merely
                  registers that a result was returned.

        '''
        
        self.logging.info(
            '*** Test Start: Verifying ERROR condition for calculating STDD on baseline.')
        
        self.sleep(ANIM_MIN_WAIT)
       
        self.inr_setup_no_patient_stdd_command_called(point_one=POINT_ONE_STDD, point_two=POINT_TWO_STDD, threshold=THRESHOLD_BASELINE_LOW)

        verdict = self.run_inr_sequence_with_ohct(
            DIGIPOT_VALUES, LOWER_INR_TIMES, WHOLE_BLOOD_FILTER)

        assert not verdict, 'INR generated a result'
        
        assert self.wait_for_serial_output(ERROR_STDD_ON_BASELINE_FAILED,
                                           timeout=30,
                                           test_step=True)
        
        self.clear_error_and_complete_to_end()
        
        self.logging.info(
            '*** Test Complete: Verifying ERROR condition for calculating STDD on baseline.')
        
        
    def test_INR_assay_stdd_calculations_verifications_no_arg(self):
        '''INR Simulated Smoke Test, Verifying STDD on baseline calculations
        This test steps through the INR process to the point of getting 
        a result on screen and verifies if the calculations of the clot time and INR are correct

        The Test requires an instrumented device and strip.

        The strip detect sample detect and fluid detect points are controlled
        via the Pi breakout, the Strip used has a scanned image of the strip
        for edge detect and a barcode for the read.

        The UI is driven via the console touch command.
        
        The tests sets parameters for the calc_inr_stdd
        before running a normal INR sequence until the 
        point of getting a valid clot time and INR Result.
        
        The test checks ERROR STATUS for calc_inr_stdd command
        when NO arguments are parsed into the command.

        .. note:: This test does not validate the actual result it merely
                  registers that a result was returned.

        '''
        
        self.logging.info(
            '*** Test Start: Verifying NO arguments when calling calc_inr_stdd.')
        
        assert not self.calc_inr_stdd(), 'CALCULATE STDD COMMAND PASSED WITH BAD ARG'
        
        self.logging.info(
            '*** Test Complete: Verifying NO arguments when calling calc_inr_stdd.')
   
   
    def test_INR_assay_stdd_calculations_verifications_invalid_arg(self):
        '''INR Simulated Smoke Test, Verifying STDD on baseline calculations
        This test steps through the INR process to the point of getting 
        a result on screen and verifies if the calculations of the clot time and INR are correct

        The Test requires an instrumented device and strip.

        The strip detect sample detect and fluid detect points are controlled
        via the Pi breakout, the Strip used has a scanned image of the strip
        for edge detect and a barcode for the read.

        The UI is driven via the console touch command.
        
        The tests sets parameters for the calc_inr_stdd
        before running a normal INR sequence until the 
        point of getting a valid clot time and INR Result.
        
        The test checks ERROR STATUS for calc_inr_stdd command
        when INVALID arguments are parsed into the command.
        point_two < point_one - BAD ARGUMENTS

        .. note:: This test does not validate the actual result it merely
                  registers that a result was returned.

        '''
        
        self.logging.info(
            '*** Test Start: Verifying INVALID arguments when calling calc_inr_stdd.')
        
        assert not self.calc_inr_stdd(POINT_TWO_STDD, POINT_ONE_STDD, THRESHOLD_BASELINE), 'CALCULATE STDD COMMAND PASSED WITH BAD ARG'
        
        self.logging.info(
            '*** Test Complete: Verifying INVALID arguments when calling calc_inr_stdd.')
