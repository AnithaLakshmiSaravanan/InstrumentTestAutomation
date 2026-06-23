'''

This test verifies that the instrument aborts the test and
displays an error when bladder decompression is not complete
within 16.7 seconds.


Ref: S-RD-DOUT-00230 SARS-CoV-2 Ab Assay Proc Spec

'''

from __future__ import absolute_import
import time

from framework.assay_general.constants import ANIM_MIN_WAIT
from framework.immuno.base_test_covid_sero import BaseTestCovidSero
from framework.immuno.immuno_constants import FMOV_COMMAND_FAILED


TIMEOUT_TOLERANCE_SECONDS = 1.5

FLUID_DECOMPRESSION_TIMEOUT_IN_SECONDS = 16.7
FLUID_DECOMPRESSION_TIMEOUT_MAX_IN_SECONDS = FLUID_DECOMPRESSION_TIMEOUT_IN_SECONDS + TIMEOUT_TOLERANCE_SECONDS


class TestCovidBladderDecompressionNotDetected(BaseTestCovidSero):

    @classmethod
    def setup_class(cls):
        pass # Performed as part of "test setup"

    @classmethod
    def teardown_class(cls, format_sd=True):
        pass # Performed as part of "test teardown"

    def setup(self):
        '''Always run at the start of each test'''
        super(TestCovidBladderDecompressionNotDetected, self).setup_class()
        super(TestCovidBladderDecompressionNotDetected, self).setup()

    def teardown(self):
        '''Always run at the end of each test'''
        super(TestCovidBladderDecompressionNotDetected, self).teardown_class(format_sd=False)
    
        
    def covid_sero_setup_no_bladder_decompression(self, log_event_string):
        
        self.covid_sero_setup_with_patient_user_setup(log_in=True,
                                                      home_screen=True,
                                                      scan_lot_file=True,
                                                      sample='Plasma')
        
        self.simulate_strip_movements_until_log_event(wait_for_value=log_event_string,
                                                      wait_timeout_secs=60,
                                                      test_step=True)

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

        self.logging.info('Timeout is: {}'.format(time_difference))
        
        is_on_timeout = False
        
        if float(time_difference) < FLUID_DECOMPRESSION_TIMEOUT_MAX_IN_SECONDS:
            is_on_timeout = True
        #
        return is_on_timeout
    
    
    def test_Covid_Sero_bladder_decompression_not_complete(self):
        '''Covid serology simulated smoke tests, bladder decompression for 
            all channels is not complete within 16.7 seconds.

            This test steps through the serology process to the point of
            the instrument decompressing the bladder down.

            The Test requires an instrumented device and strip.

            The strip detect sample detect and fluid detect points are controlled
            via the Pi breakout, the Strip used has a scanned image of the strip
            for edge detect and a barcode for the read.

            The UI is driven via the console touch command.

            This test could be read as::
                Given the UUT is ready to measure serology
                Given that the bladder decompression for all
                channels is not detected within 16.7 seconds
                The instrument throws an error and times out.

        '''
        
        self.logging.info(
            '*** Test Start: Covid serology simulated test - bladder decompression not complete for all channels.')
        
        verdict = self.covid_sero_setup_no_bladder_decompression('PV 5 0 55;')
        
        self.sleep(ANIM_MIN_WAIT)
        
        self.clear_test_operational_error()
        
        self.complete_to_end(wait_for_test_screen=False, finish_from_test_result=False, open_the_door=False)

        assert verdict, 'ERROR: Error not detected or timeout is incorrect'
        
        self.logging.info(
            '*** Test Complete: Covid serology simulated test - bladder decompression not complete for all channels.')
