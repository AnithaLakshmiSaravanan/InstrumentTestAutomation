"""
Test for D-Dimer assay bladder decompression timeout.

This test verifies that the instrument aborts the test and
displays an error when bladder decompression is not complete
within 16.7 seconds.

Ref: S-RD-DOUT-00141 D-dimer Assay Proc Spec.
"""

from __future__ import absolute_import
import time

from framework.assay_general.constants import ANIM_MIN_WAIT
from framework.immuno.base_test_ddimer import BaseTestDDimer
from framework.immuno.immuno_constants import (FMOV_COMMAND_FAILED, FMOV_BLADDER_TWO_TARGET_ONE,
                                               FMOV_BLADDER_FOUR_TARGET_ONE, FMOV_BLADDER_EIGHT_TARGET_ONE)

FLUID_DECOMPRESSION_TIMEOUT_MIN_IN_SECONDS = 16.7
FLUID_DECOMPRESSION_TIMEOUT_MAX_IN_SECONDS = 17.7


class TestDDimerBladderDecompressionNotDetected(BaseTestDDimer):


    @classmethod
    def setup_class(cls):
        pass # Performed as part of "test setup"

    @classmethod
    def teardown_class(cls, format_sd=True):
        pass # Performed as part of "test teardown"

    def setup(self):
        '''Always run at the start of each test'''
        super(TestDDimerBladderDecompressionNotDetected, self).setup_class()
        super(TestDDimerBladderDecompressionNotDetected, self).setup()

    def teardown(self):
        '''Always run at the end of each test'''
        super(TestDDimerBladderDecompressionNotDetected, self).teardown_class(format_sd=False)

        
    def immuno_setup_no_bladder_decompression(self, log_event_string):
        """
           Set up D-Dimer test without bladder decompression.

           This test Simulates the D-Dimer process to the point of bladder decompression,
           ensuring the system times out and throws an error if decompression is
           not detected within the specified time.

           Args:
               log_event_string (str): Log event string to simulate strip movements.

           Returns:
               bool: True if timeout is correctly detected, False otherwise.
           """
        
        self.ddimer_setup_with_patient_user_setup(log_in=True,
                                                  home_screen=True,
                                                  scan_lot_file=True,
                                                  sample='Plasma')
        
        self._wait_for_heating_complete()

        self.simulate_strip_movements_until_log_event(log_event_string,
                                                      60, test_step=True)

        self.wait_for_serial_output(
            'RSP:{TYPE:FLIFTUP',
            timeout=90,
            test_step=True)
        
        time_1 = time.time()

        self.wait_for_serial_output(
            FMOV_COMMAND_FAILED,
            timeout=60,
            test_step=False,
        )

        time_2 = time.time()

        time_difference = float(time_2) - float(time_1)
        
        time_difference = round(time_difference)

        self.logging.info(f'Timeout is: {time_difference}')
        
        is_on_timeout=False
        
        if (FLUID_DECOMPRESSION_TIMEOUT_MIN_IN_SECONDS <= float(time_difference) < FLUID_DECOMPRESSION_TIMEOUT_MAX_IN_SECONDS):
            is_on_timeout=True
            
        return is_on_timeout
    

    def test_DDimer_bladder_decompression_not_complete_channel_1(self):
        """
               Validate behavior when bladder decompression is not complete within 16.7 seconds for channel 1.

               This test simulates the D-Dimer process, ensuring the instrument throws
               an error and times out if bladder decompression is not detected within
               the specified time for channel 1.

               Raises:
                   AssertionError: If the error is not detected or the timeout is incorrect.
               """

        self.logging.info(
            '*** Test Start: D-Dimer simulated system test - bladder decompression not complete for channel 1.')
        
        verdict = self.immuno_setup_no_bladder_decompression('PV 1 0 55;')
        
        self.sleep(ANIM_MIN_WAIT)
        
        self.clear_test_operational_error()

        self.complete_to_end(wait_for_test_screen=False, finish_from_test_result=False, open_the_door=False)

        assert verdict, 'FAIL: Error not detected or timeout is incorrect'

        self.logging.info(
            '*** Test Complete: D-Dimer simulated system tests - bladder decompression not complete for channel 1.')
           
        
    def test_DDimer_bladder_decompression_not_complete_channel_2(self):
        """
               Validate behavior when bladder decompression is not complete within 16.7 seconds for channel 2.

               This test simulates the D-Dimer process, ensuring the instrument throws
               an error and times out if bladder decompression is not detected within
               the specified time for channel 2.

               Raises:
                   AssertionError: If the error is not detected or the timeout is incorrect.
               """
        
        self.logging.info(
            '*** Test Start: D-Dimer simulated system test - bladder decompression not complete for channel 2.')
        
        verdict = self.immuno_setup_no_bladder_decompression(FMOV_BLADDER_TWO_TARGET_ONE)

        self.sleep(ANIM_MIN_WAIT)
        
        self.clear_test_operational_error()

        self.complete_to_end(wait_for_test_screen=False, finish_from_test_result=False, open_the_door=False)

        assert verdict, 'FAIL: Error not detected or timeout is incorrect'

        self.logging.info(
            '*** Test Complete: D-Dimer simulated system tests - bladder decompression not complete for channel 2.')
        

    def test_DDimer_bladder_decompression_not_complete_channel_3(self):
        """
               Validate behavior when bladder decompression is not complete within 16.7 seconds for channel 3.

               This test simulates the D-Dimer process, ensuring the instrument throws
               an error and times out if bladder decompression is not detected within
               the specified time for channel 3.

               Raises:
                   AssertionError: If the error is not detected or the timeout is incorrect.
               """
        
        self.logging.info(
            '*** Test Start: D-Dimer simulated system test - bladder decompression not complete for channel 3.')
        
        verdict = self.immuno_setup_no_bladder_decompression(FMOV_BLADDER_FOUR_TARGET_ONE)
        
        self.sleep(ANIM_MIN_WAIT)
        
        self.clear_test_operational_error()

        self.complete_to_end(wait_for_test_screen=False, finish_from_test_result=False, open_the_door=False)

        assert verdict, 'FAIL: Error not detected or timeout is incorrect'

        self.logging.info(
            '*** Test Complete: D-Dimer simulated system tests - bladder decompression not complete for channel 3.')
        

    def test_DDimer_bladder_decompression_not_complete_channel_4(self):
        """
             Validate behavior when bladder decompression is not complete within 16.7 seconds for channel 4.

             This test simulates the D-Dimer process, ensuring the instrument throws
             an error and times out if bladder decompression is not detected within
             the specified time for channel 4.

             Raises:
                 AssertionError: If the error is not detected or the timeout is incorrect.
             """
        
        self.logging.info(
            '*** Test Start: D-Dimer simulated system test - bladder decompression not complete for channel 4.')
        
        verdict = self.immuno_setup_no_bladder_decompression(FMOV_BLADDER_EIGHT_TARGET_ONE)

        self.sleep(ANIM_MIN_WAIT)
        
        self.clear_test_operational_error()

        self.complete_to_end(wait_for_test_screen=False, finish_from_test_result=False, open_the_door=False)

        assert verdict, 'FAIL: Error not detected or timeout is incorrect'

        self.logging.info(
            '*** Test Complete: D-Dimer simulated system tests - bladder decompression not complete for channel 4.')


