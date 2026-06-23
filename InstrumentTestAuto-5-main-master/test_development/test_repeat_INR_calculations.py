'''
Created on 25 Sep 2017

@author: jgf
'''

from __future__ import absolute_import
from framework.GPIO.gpio_constants import LED_LOOKUP
from framework.inr.inr_constants import DIGIPOT_VALUES, LOWER_INR_TIMES, LED_AS_WHITE_VALUE
from framework.assay_general.constants import LOT_FILE_ONE, GENERAL_USER_PWD, WHOLE_BLOOD_FILTER
from framework.inr.calculations import BaseTestCalculations



class TestInrRepeat(BaseTestCalculations):

    def test_INR_repeat(self):
        '''Repeated INR Simulated Smoke Test, Low INR Range

        This test steps through the INR process three times and return to the
        home screen after displaying the test result on the screen

        The Test requires an instrumented device and strip.

        The strip detect sample detect and fluid detect points are conterolled
        via the Pi breakout, the Strip used has a scanned image of the strip
        for edge detect and a barcode for the read.

        The UI is driven via the console touch command.

        This test could be read as::

            Given the UUT is ready to measure INR
            When the UUT runs through the test multiple times in a row
            Then an appropriate INR result is displayed each time

        .. note:: This test does not validate the actual result it merely
                  registers that a result was returned.


        '''

        number_of_test_loops = 3
        loop_delay = 3

        def run_inr_loop():
            self.inr_setup_no_patient_no_login()

            verdict = self.run_inr_sequence_with_ohct( DIGIPOT_VALUES,
                                                       LOWER_INR_TIMES,
                                                       WHOLE_BLOOD_FILTER)

            self.complete_to_end()

            assert verdict, 'INR failed to generate result'

            self.sleep(5)

            result = self.verify_calculations(clotTime_only = False)

            assert result, 'Failed to calculate Clot Time/INR value'

            self.logging.info(
                '*** Test Complete: Downloading .MES file, parsing it after INR test and verify clot time and INR calculations')

            #self.check_delete_lot_file(LOT_FILE)
            self.delete_file(LOT_FILE_ONE)

        msg = '*** Test Start: Repeat Test Loop ***'
        self.logging.info(msg)

        # Log in
        self.do_login(GENERAL_USER_PWD)

        for x in range(number_of_test_loops):
            loop_number = x + 1
            msg = '*** Test Start Loop: Repeat Test Loop Number: {!s} ***'.format(
                loop_number)
            self.strip.write_pot(LED_LOOKUP["LED_0"], LED_AS_WHITE_VALUE)
            self.logging.info(msg)
            run_inr_loop()
            msg = '*** End Loop: Repeat Test Loop Number: {!s} ***'.format(
                loop_number)
            self.logging.info(msg)
            self.sleep(loop_delay)

        msg = '*** Test Complete: Repeat Test Loop ***'
        self.logging.info(msg)
