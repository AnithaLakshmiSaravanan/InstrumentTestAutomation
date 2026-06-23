'''
Created on 22 Jan 2019

@author: TP

'''

from __future__ import absolute_import
from framework.inr.calculations import BaseTestCalculations
from framework.assay_general.constants import WHOLE_BLOOD_FILTER
from framework.inr.inr_constants import (DIGIPOT_VALUES, LOWER_INR_TIMES, LED_INITIAL_DROP)

    

class TestTsNotFound(BaseTestCalculations):


    def inr_setup_no_patient_TS_not_found(self,
                                          log_in=True,
                                          home_screen=True,
                                          scan_lot_file=True,
                                          patient_id=None,
                                          first_name=None,
                                          last_name=None,
                                          use_plasma=False):

        self.inr_setup_with_patient_user_setup(log_in, home_screen, scan_lot_file,
                                               patient_id, first_name, last_name,
                                               use_plasma)

        self.self_check_before_inr()

        self._add_sample()

        self._close_the_door()

        self._wait_for_spectro_scan_indication()

        # Wait for 400 ms before turning LED on after taking dark spectrometer scan.
        self.sleep(0.4)

        self._wait_for_fluid_move_indication()

        self._move_fluid_to_position_1()

        # This is creating a notch in the third and fourth scans
        self.sleep(0.8)
        self._turn_on_led_for_edge_detect(30)
        self.sleep(0.2)
        self._turn_on_led_for_edge_detect(LED_INITIAL_DROP)

        # This is the 2nd mov after fluid is already at pos 1
        self._move_fluid_to_position_2()


    def test_INR_TS_not_found(self):
        ''' Verifying INRP082
        This test steps through the INR process to the point of getting
        a result on screen, creates a .csv file with spectra readings
         and verifies that TS is not found in the first 5 scans.

        The Test requires an instrumented device and strip.

        The strip detect sample detect and fluid detect points are controlled
        via the Pi breakout, the Strip used has a scanned image of the strip
        for edge detect and a barcode for the read.

        The UI is driven via the console touch command.

        This test could be read as::

            Given the UUT is ready to measure INR
            When a sample is applied
            When the door is closed
            When the fluid detects are triggered
            When a suitable illumination profile is given
            Then .csv file is created with spectra readings
            and TS is not found in the first 11 scans.

        .. note:: This test does not validate the actual result it merely
                  registers that a result was returned.

        '''

        self.logging.info(
            '*** Test Start: Verify TS is not found in the first 11 scans.')

        self.inr_setup_no_patient_TS_not_found()

        verdict = self.run_inr_sequence_with_ohct(
            DIGIPOT_VALUES, LOWER_INR_TIMES, WHOLE_BLOOD_FILTER)

        self.complete_to_end()

        assert verdict, 'INR failed to generate result'

        self.sleep(5)

        result = self.verify_TS()

        assert result, 'FAIL: Failed to find TS or TS was found within the first 11 scans'

        self.logging.info(
            '*** Test Complete: Verify TS is not found in the first 11 scans.')
