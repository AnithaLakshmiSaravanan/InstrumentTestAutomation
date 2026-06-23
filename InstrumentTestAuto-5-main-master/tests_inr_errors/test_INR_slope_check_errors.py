'''
Created on 8th April

@author: TP

'''

from __future__ import absolute_import
from framework.inr.base_test_inr import BaseTestInr
from framework.inr.inr_constants import (DIGIPOT_VALUES, LOWER_INR_TIMES,
                                         POINT_TWO_SLOPE, POINT_TWO_SLOPE_HIGH, 
                                         THRESHOLD_SLOPE, THRESHOLD_SLOPE_HIGH, LED_INITIAL_DROP)
from framework.assay_general.constants import ANIM_MIN_WAIT, WHOLE_BLOOD_FILTER

ERROR_SLOPE_THRESHOLD_CHECK_FAILED = 'ErrorCode=2416 (ERROR_SLOPE_THRESHOLD_CHECK_FAILED)'
ERROR_BAD_ARGS = 'ErrorCode=1001 (ERROR_BAD_ARGS)'


class TestCTSCError(BaseTestInr):
    
    @classmethod
    def setup_class(cls):
        pass  # The normal setup procedure will be performed for every test
    
    @classmethod
    def teardown_class(cls):
        pass  # the normal teardown procedure will be performed for every test
    
    
    def setup(self):
        '''run at the start of every test'''
        super(TestCTSCError, self).setup_class()
        super(TestCTSCError, self).setup()


    def teardown(self):
        '''run at the end of every test'''
        super(TestCTSCError, self).teardown_class()
            
    
    def inr_setup_no_patient_ctsc_command_called(self, log_in=True,
                                                          home_screen=True,
                                                          scan_lot_file=True,
                                                          patient_id=None,
                                                          first_name=None,
                                                          last_name=None,
                                                          use_plasma=False,
                                                          initial_drop=True,
                                                          slope=None,
                                                          point_two=None):
        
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
        
        assert self.clot_time_slope_check(slope, point_two), 'CTSC COMMAND FAILED'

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
    
    
    def test_INR_assay_slope_calculations_verifications_error(self):
        '''INR Simulated Smoke Test, Verifying clot time slope check calculations
        This test steps through the INR process to the point of getting 
        an invalid INR result because of ERROR in clot time slope check.

        The Test requires an instrumented device and strip.

        The strip detect sample detect and fluid detect points are controlled
        via the Pi breakout, the Strip used has a scanned image of the strip
        for edge detect and a barcode for the read.

        The UI is driven via the console touch command.
        
        The tests sets parameters for the CTSC
        before running a normal INR sequence until the 
        point of getting a valid clot time and INR Result.
        
        The test checks ERROR STATUS for the CTSC command
        when the clot time slope is LESS the threshold.
    
        Then the test is aborted after reporting ERROR 2416.
        
        .. note:: This test does not validate the actual result it merely
                  registers that a result was returned.

        '''
        
        self.logging.info(
            '*** Test Start: Verifying ERROR condition for clot time slope check command.')
        
        self.sleep(ANIM_MIN_WAIT)
        
        try:
           
            self.inr_setup_no_patient_ctsc_command_called(slope=THRESHOLD_SLOPE_HIGH, point_two=POINT_TWO_SLOPE)
    
            verdict = self.run_inr_sequence_with_ohct(
                DIGIPOT_VALUES, LOWER_INR_TIMES, WHOLE_BLOOD_FILTER)
    
            assert not verdict, 'INR generated a result'
            
            assert self.wait_for_serial_output(ERROR_SLOPE_THRESHOLD_CHECK_FAILED,
                                               timeout=20,
                                               test_step=True)
        
        except AssertionError:
            raise
        
        finally:
            self.clear_error_and_complete_to_end()
        
        self.logging.info(
            '*** Test Complete: Verifying ERROR condition for clot time slope check command.')
        
        
    def test_INR_assay_slope_calculations_verifications_no_arg(self):
        '''INR Simulated Smoke Test, Verifying clot time slope check calculations
        This test steps through the INR process but sets the parameters
        for clot time slope check before starting test with no arguments.

        The Test requires an instrumented device and strip.

        The strip detect sample detect and fluid detect points are controlled
        via the Pi breakout, the Strip used has a scanned image of the strip
        for edge detect and a barcode for the read.

        The UI is driven via the console touch command.
        
        The tests sets parameters for the CTSC
        before running a normal INR sequence until the 
        point of getting a valid clot time and INR Result.
        
        The test checks ERROR STATUS for the CTSC command
        when the command is called with NO arguments.
        
        Then the test is aborted.

        .. note:: This test does not validate the actual result it merely
                  registers that a result was returned.

        '''
        
        self.logging.info(
            '*** Test Start: Verifying NO arguments when calling clot time slope check command.')
        
        assert not self.clot_time_slope_check(), 'CTSC COMMAND PASSED WITH BAD ARG'
        
        self.logging.info(
            '*** Test Complete: Verifying NO arguments when calling clot time slope check command.')
        

    def test_INR_assay_slope_calculations_verifications_invalid_arg(self):
        '''INR Simulated Smoke Test, Verifying clot time slope check calculations
        This test steps through the INR process but sets the parameters
        for clot time slope check before starting test with invalid arguments.

        The Test requires an instrumented device and strip.

        The strip detect sample detect and fluid detect points are controlled
        via the Pi breakout, the Strip used has a scanned image of the strip
        for edge detect and a barcode for the read.

        The UI is driven via the console touch command.
        
        The tests sets parameters for the CTSC
        before running a normal INR sequence until the 
        point of getting a valid clot time and INR Result.
        
        The test checks ERROR STATUS for the CTSC command
        when the command is called with INVALID arguments.
        
        point_two > TFinish Index
        
        The test is then aborted.

        .. note:: This test does not validate the actual result it merely
                  registers that a result was returned.

        '''
        
        self.logging.info(
            '*** Test Start: Verifying INVALID arguments when calling clot time slope check command.')
        
        self.sleep(ANIM_MIN_WAIT)
        
        try:
            
            self.inr_setup_no_patient_ctsc_command_called(slope=THRESHOLD_SLOPE, point_two=POINT_TWO_SLOPE_HIGH)
    
            verdict = self.run_inr_sequence_with_ohct(
                DIGIPOT_VALUES, LOWER_INR_TIMES, WHOLE_BLOOD_FILTER)
    
            assert not verdict, 'INR generated a result'
            
            assert self.wait_for_serial_output(ERROR_BAD_ARGS,
                                               timeout=30,
                                               test_step=True)
            
        except AssertionError:
            raise
        
        finally:
            self.clear_error_and_complete_to_end()
        
        self.logging.info(
            '*** Test Complete: Verifying INVALID arguments when calling clot time slope check command.')
