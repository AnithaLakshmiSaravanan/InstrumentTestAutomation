'''
Created on 25 Sep 2017

@author: lm
'''

from framework.GPIO.gpio_constants import LED_LOOKUP
from framework.GPIO.debug_ctrl import DebugPiGPIO
import time

from framework.inr.base_test_inr import BaseTestInr

from framework.inr.inr_constants import (DIGIPOT_VALUES, LOWER_INR_TIMES, LED_AS_WHITE_VALUE)
from framework.assay_general.constants import ANIM_MED_WAIT, WHOLE_BLOOD_FILTER

DELAY_10MS_FOR_FAULT_FLAG = 0.01

class TestInrLotfileFilesystem(BaseTestInr):

    @classmethod
    def setup_class(cls):
        # Module uses Raspberry Pi GPIO toggles defined in the PiGPIO library (inr_2.py) to indicated the following:
        # - TP12 (RPi pin 12) driven high at the start of a test, low at the end (in this module)
        # - TP13 (RPi pin 13) driven high at the start of a test, low at the end (in this module)
        # - TP15 (RPi pin 15) driven high then low around the door open event handler and wait for response, and also around the door closed function (see base_test_inr.py)
        # Allows a logic analyser to trigger on any CI fault that occurs, observe when the test run started and when the door open and close events were expected.
        DebugPiGPIO().set_debugIO_CI_running(True)      # GPIO pin - signal start of CI run
        DebugPiGPIO().set_debugIO_CI_failed(False)      # GPIO pin - clear fault flag
        DebugPiGPIO().set_debugIO_CI_event(False)       # GPIO pin - clear event flag
        super(TestInrLotfileFilesystem, cls).setup_class()


    def test_INR_repeat_lotfile_fetched_from_filesystem(self):
        '''Test for loftile fetched from the filesystem during an INR assay

        This test steps through the INR process to the point of
        getting a result on screen.

        The Test requires an instrumented device and strip as well as a valid NFC card

        The strip detect sample detect and fluid detect points are controlled
        via the Pi breakout, the Strip used has a scanned image of the strip
        for edge detect and a barcode for the read.

        The UI is driven via the console touch command.

        This test could be read as::

            Given the UUT has run an INR test successfully
            Given the UUT has succesfully fetced the lotfile from an NFC card
            Given the UUT has saved the lotfile on the filesystem
            When the UUT runs subsequent tests
            Then the lotfile is fetched from the filesystem

        '''
        try:
            self.inr_setup_no_patient()

            verdict = self.run_inr_sequence_with_ohct(DIGIPOT_VALUES,
                                                      LOWER_INR_TIMES,
                                                      WHOLE_BLOOD_FILTER)

            self.complete_to_end()

            assert verdict, 'INR failed to generate result'
            self.sleep(ANIM_MED_WAIT)

            for x in range(3):
                loop_number = x + 1
                msg = '*** Start: Repeat Test Loop Number: {!s} ***'.format(
                    loop_number)

                self.strip.write_pot(LED_LOOKUP["LED_0"], LED_AS_WHITE_VALUE)
                self.logging.info(msg)
                self.inr_setup_no_patient_no_login_lotfile_not_deleted()

                # Run INR and verify a result is presented
                verdict = self.run_inr_sequence_with_ohct(DIGIPOT_VALUES,
                                                          LOWER_INR_TIMES,
                                                          WHOLE_BLOOD_FILTER)
                self.complete_to_end()
                assert verdict, 'INR failed to generate result'

                msg = '*** End - Repeat Test Loop Number: {!s} ***'.format(
                    loop_number)
                self.logging.info(msg)
                self.sleep(3)


            self.logging.info(
                '*** Test Complete: INR Simulated Smoke Test, TestInrLotfileFilesystem')

        except AssertionError as e:
            DebugPiGPIO().set_debugIO_CI_failed(True)    # GPIO pin - fault occured set ouput.
            time.sleep(DELAY_10MS_FOR_FAULT_FLAG)   # ensure the fault flag is set for a miniumum of 10ms
            raise e

        finally:
            DebugPiGPIO().set_debugIO_CI_running(False)  # GPIO pin - clear the running flag on exit.
            DebugPiGPIO().set_debugIO_CI_failed(False)   # GPIO pin - clear the fault pin on exit.
