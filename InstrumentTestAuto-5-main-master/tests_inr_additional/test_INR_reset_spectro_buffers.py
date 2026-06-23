'''
Created on 24th of March 2020

This test verifies SRS 4512.
Before starting a test, the software shall
re-initialise the spectrometer data buffers 

@author: tp

'''

from __future__ import absolute_import
import numpy as np

from framework.application import application
from framework.assay_general.constants import WHOLE_BLOOD_FILTER, ANIM_MIN_WAIT
from framework.inr.calculations import BaseTestCalculations
from framework.inr.inr_constants import (DIGIPOT_VALUES, LOWER_INR_TIMES, LED_INITIAL_DROP)



class TestResetSpectroBuffers(BaseTestCalculations):
    
        
    def inr_setup_no_patient_initialise_spectro_buffers(self,
                                                       log_in=False,
                                                       home_screen=True,
                                                       scan_lot_file=False,
                                                       patient_id=None,
                                                       first_name=None,
                                                       last_name=None,
                                                       use_plasma=False,
                                                       initial_drop=True):

        self.inr_setup_with_patient_user_setup(log_in, home_screen, scan_lot_file,
                                               patient_id, first_name, last_name,
                                               use_plasma)
        
        is_spectro_buffer_initialised = self.get_initial_spectro_buffer()

        self.self_check_before_inr()

        # Make sure LED is off before adding sample.
        self._turn_off_led_after_edge_detect()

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

        return is_spectro_buffer_initialised
        
    
    def get_initial_spectro_buffer(self):
        
        #'INS SPDG 4 0 0'
        data_type = 4 # data type 4 = Temporal
        channel = 0 # The channel to which the results pertain.
        wet_dry = 0 # Selects whether the wet or dry is printed. 1 = wet data

        wait_for = 'ERROR_NO_DATA_SUPPLIED'

        command = application.get_scan_data(data_type, channel, wet_dry)

        result = self.wait_for_serial_output(wait_for, timeout=20,
            test_step=False, wrapped_command=command, verbose=False)
        
        return result
        
        
    def get_spectro_buffer_values(self):
        
        status, SPDG_data = self.get_spdg()
        
        spectro_data = np.asarray(SPDG_data).astype(float)
        
        #spectro_data = np.transpose(spectro_data)
        
        return status, spectro_data
         
    
    def are_spectro_data_buffers_populated(self, spectro_buffer_after_test):
        empty_buffer = False
        
        for idx in range (0, len(spectro_buffer_after_test)):
            pixel_data_arr = spectro_buffer_after_test[idx]
            pixel_data = np.array(pixel_data_arr).tolist()
            # Check if list of each pixel data scan is empty
            if not pixel_data:
                self.logging.info("Empty list of pixel data: {} for scan {}".format(pixel_data, idx))
                empty_buffer = True
                
        return empty_buffer
            
              
    def test_INR_reset_spectro_data_buffers(self):
        '''INR Simulated Smoke Test, Verifying Before starting a test,
        the software shall re-initialise the spectrometer data buffers 
        This test steps through the INR process to the point of getting a
        result on screen and verifies that the spectrometer data buffers
        will be re-iniialised to default values before starting a new test.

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
            Then a correct INR result is displayed
            and the spectrometer data buffers are
            re-initialised before starting a new test.

        .. note:: This test does not validate the actual result it merely
                  registers that a result was returned.

        '''

        self.logging.info(
            '*** Test Start: Verifying SRS-4512 - Spectrometer data buffers re-initialised.')
       
        self.inr_setup_no_patient()

        verdict = self.run_inr_sequence_with_ohct(
            DIGIPOT_VALUES, LOWER_INR_TIMES, WHOLE_BLOOD_FILTER)
        
        self.complete_to_end()

        assert verdict, 'INR failed to generate result'
        
        self.sleep(ANIM_MIN_WAIT)
        
        status, spectro_buffer_output_after_test = self.get_spectro_buffer_values()
        
        assert status, 'ERROR: Failed to get spectro data from buffer.'
        
        empty_buffer = self.are_spectro_data_buffers_populated(spectro_buffer_output_after_test)
        
        assert not empty_buffer, 'ERROR: Failed to populate spectro meas parameters.'
        
        is_spectro_buffer_initialised = self.inr_setup_no_patient_initialise_spectro_buffers()
        
        assert is_spectro_buffer_initialised, 'ERROR: Failed to get spectro data from buffer.'
        
        verdict = self.run_inr_sequence_with_ohct(
            DIGIPOT_VALUES, LOWER_INR_TIMES, WHOLE_BLOOD_FILTER)
        
        self.complete_to_end()

        assert verdict, 'INR failed to generate result'
        
        self.logging.info(
            '*** Test Complete: Verifying SRS-4514 - Spectrometer data buffers re-initialised.')
