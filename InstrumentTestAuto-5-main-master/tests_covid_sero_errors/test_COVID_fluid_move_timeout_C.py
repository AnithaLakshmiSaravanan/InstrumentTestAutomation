'''

This test verifies that the instrument displays and error when
fluid in channels is not detected at Zone C within 30 seconds.

Ref: S-RD-DOUT-00230 SARS-CoV-2 Ab Assay Proc Spec

'''

from __future__ import absolute_import
from framework.assay_general.constants import ANIM_MIN_WAIT
from framework.immuno.base_test_covid_sero import BaseTestCovidSero
from framework.immuno.immuno_constants import (SPSC_COMMAND_ACCEPTED, ERROR,
                                               THRESH_CHECK_OK_MESSAGE, ERROR_THRESH_CHECK_FAILED,
                                               FMOV_ALL_BLADDERS_TARGET_FOUR, FMIX_COMMAND_INDICATOR)


FLUID_MOVE_TIMEOUT_IN_SECONDS = 30.0
FLUID_MOVE_TIMEOUT_MAX_IN_SECONDS = FLUID_MOVE_TIMEOUT_IN_SECONDS + 1.0


class TestCovidSeroFluidNotDetectedZoneC(BaseTestCovidSero):

        
    def run_covid_sero_sequence_no_fluid_move_zone_C(self):
        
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
        
        time_difference = self.get_response_time_for_fluid_error_message_038(FMOV_ALL_BLADDERS_TARGET_FOUR)

        self.logging.info('Timeout is: {}'.format(time_difference))
        
        is_on_timeout = False
        
        if float(time_difference) < FLUID_MOVE_TIMEOUT_MAX_IN_SECONDS:
            is_on_timeout = True
            
        return is_on_timeout
    
        
    def test_Covid_Sero_fluid_not_seen_in_channel_zone_C(self):
        '''Covid serology simulated smoke tests, fluid not detected at Zone C within 30 seconds.

            This test steps through the serology process to the point of
            the instrument moving the fluid to Zone C and timing out.

            The Test requires an instrumented device and strip.

            The strip detect sample detect and fluid detect points are controlled
            via the Pi breakout, the Strip used has a scanned image of the strip
            for edge detect and a barcode for the read.

            The UI is driven via the console touch command.

            This test could be read as::
                Given the UUT is ready to measure serology
                Given that the fluid does not reach Zone C
                within 30 seconds
                The instrument throws an error and times out.

        '''
        
        self.logging.info(
            '*** Test Start: Covid serology simulated smoke test - fluid does not reach Zone C.')
        
        self.covid_sero_setup_no_patient_details()
        
        verdict = self.run_covid_sero_sequence_no_fluid_move_zone_C()
        
        self.sleep(ANIM_MIN_WAIT)
        
        self.clear_error_and_complete_to_end()

        assert verdict, 'ERROR: Error not detected or timeout is incorrect'
        
        assert self.is_last_test_invalid(), "Expected invalid test result"
        
        self.logging.info('*** Test Complete: Covid serology simulated smoke tests - fluid does not reach Zone C.')
