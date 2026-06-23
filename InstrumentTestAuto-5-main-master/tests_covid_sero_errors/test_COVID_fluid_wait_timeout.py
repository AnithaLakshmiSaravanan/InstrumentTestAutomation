'''
Created on 17th August 2020

This test verifies that the instrument aborts the test and
displays an error when fluid wait is not complete within 10 seconds.

Ref: S-RD-DOUT-00230 SARS-CoV-2 Ab Assay Proc Spec

@author: TP
'''

from __future__ import absolute_import
from framework.assay_general.constants import ANIM_MIN_WAIT, PVREL_INDICATOR
from framework.immuno.base_test_covid_sero import BaseTestCovidSero
from framework.immuno.immuno_constants import (SPSC_COMMAND_ACCEPTED, ERROR, THRESH_CHECK_OK_MESSAGE,
                                               ERROR_THRESH_CHECK_FAILED, FWAIT_COMMAND_ACCEPTED,
                                               FMIX_COMMAND_INDICATOR)


FLUID_WAIT_TIMEOUT_MIN_IN_SECONDS = 9.5
FLUID_WAIT_TIMEOUT_MAX_IN_SECONDS = 10.5


class TestCovidSeroFluidWaitNotCompleted(BaseTestCovidSero):

        
    def run_covid_sero_sequence_fluid_wait_not_completed(self):
        
        self.wait_for_serial_output(SPSC_COMMAND_ACCEPTED,
                                    timeout=240,
                                    error_condition=ERROR)
        
        self.wait_for_serial_output(THRESH_CHECK_OK_MESSAGE,
                                    test_step=False,
                                    timeout=60,
                                    error_condition=ERROR_THRESH_CHECK_FAILED)

        self._simulate_fluid_mov_in_all_channels_to_target_A_and_B()

        for i in range(4):
            self.wait_for_serial_output(FMIX_COMMAND_INDICATOR,
                                        timeout=120,
                                        test_step=True)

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
                                    error_condition=ERROR)

        time_difference = self.get_response_time_for_fluid_command_timeout(FWAIT_COMMAND_ACCEPTED)

        self.logging.info('Timeout is: {}'.format(time_difference))
        
        is_on_timeout = False
        
        if FLUID_WAIT_TIMEOUT_MIN_IN_SECONDS <= float(time_difference) < FLUID_WAIT_TIMEOUT_MAX_IN_SECONDS:
            is_on_timeout = True
            
        return is_on_timeout
    
        
    def test_Covid_Sero_fluid_wait_not_complete(self):
        '''Covid serology simulated smoke tests, fluid wait not completed within 10 seconds.

            This test steps through the serology process to the point of
            the instrument waiting for fluid move to be present at bladder decompression.

            The Test requires an instrumented device and strip.

            The strip detect sample detect and fluid detect points are controlled
            via the Pi breakout, the Strip used has a scanned image of the strip
            for edge detect and a barcode for the read.

            The UI is driven via the console touch command.

            This test could be read as::
                Given the UUT is ready to measure antigen
                Given that the fluid wait is not complete
                within 10 seconds
                The instrument throws an error and times out.

        '''
        
        self.logging.info(
            '*** Test Start: Covid serology simulated test - fluid wait is not complete.')
        
        self.covid_sero_setup_no_patient_details()
        
        verdict = self.run_covid_sero_sequence_fluid_wait_not_completed()
        
        self.sleep(ANIM_MIN_WAIT)
        
        self.clear_error_and_complete_to_end()

        assert verdict, 'ERROR: Error not detected or timeout is incorrect'
        
        assert self.is_last_test_invalid(), "Expected invalid test result"
        
        self.logging.info(
            '*** Test Complete: Covid serology simulated test - fluid wait is not complete.')
