'''
Created on 17th of March 2020

This test verifies SRS 4513.
Before starting a test the software shall re-initialise
the clot time analysis parameters to the default values.

@author: tp

'''

from __future__ import absolute_import
from framework.application import application
from framework.assay_general.constants import WHOLE_BLOOD_FILTER, OK_STATUS
from framework.inr.base_test_inr import BaseTestInr
from framework.inr.inr_constants import (DIGIPOT_VALUES, LOWER_INR_TIMES)


VAL_INITIALISED = 0.0


class TestResetClotTimeParams(BaseTestInr):

        
    def inr_setup_no_patient_initialise_params(self):
        self.inr_setup_no_patient_no_fuild_move(log_in=False,
                                                home_screen=True,
                                                scan_lot_file=False)
        
        CT_params_output = self.get_clot_time_analysis_params()
        
        # This is the 2nd mov after fluid is already at pos 1
        self._move_fluid_to_position_2()

        return CT_params_output
        
        
    def get_clot_time_analysis_params(self):
        
        cmd = application.get_params_time_based_assay()

        wait_string = OK_STATUS
        output = self.wait_for_serial_output(
            wait_string,
            wrapped_command=cmd,
            test_step=False,
            timeout=25
        )
        
        return output
    
    
    def return_clot_time_analysis_params(self, output):  
        clot_time_params = []
        
        output_lines = output.replace("\r", "").split("\n")

        for line in output_lines:
            if "amplitude" in line:
                value = line.split("=")[1].strip()
                value = float(value)
                clot_time_params.append(value)
                
        return clot_time_params
    
    
    def are_clot_time_params_initialised(self, CT_params_initial):
        val_initialised = True
        
        for val in CT_params_initial:
            if val != VAL_INITIALISED:
                val_initialised = False
                
        return val_initialised
         
    
    def are_clot_time_params_changed(self, CT_params_initial, CT_params_after_test):
        val_changed = True
        
        for idx, val_initial in enumerate(CT_params_initial):
            val_after = CT_params_after_test[idx]
            if val_initial == val_after:
                val_changed = False
                
        return val_changed
            
              
    def test_INR_reset_clot_time_params(self):
        '''INR Simulated Smoke Test, Verifying re-initialisation of clot
        time analysis parameters to default values.
        This test steps through the INR process to the point of getting a
        result on screen and verifies that the clot time analysis parameters
        will be re-initialised before to default values before starting a new test.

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
            and the clot time analysis parameters
            are re-initialised to default values.

        .. note:: This test does not validate the actual result it merely
                  registers that a result was returned.

        '''

        self.logging.info(
            '*** Test Start: Verifying SRS-4513 - clot time analysis parameters re-initialised.')
       
        self.inr_setup_no_patient()

        verdict = self.run_inr_sequence_with_ohct(
            DIGIPOT_VALUES, LOWER_INR_TIMES, WHOLE_BLOOD_FILTER)
        
        self.complete_to_end()

        assert verdict, 'INR failed to generate result'
        
        CT_params_output = self.get_clot_time_analysis_params()
        
        CT_params_after_test = self.return_clot_time_analysis_params(CT_params_output)
        
        CT_params_output = self.inr_setup_no_patient_initialise_params()
        
        CT_params_initial = self.return_clot_time_analysis_params(CT_params_output)
        
        initialised = self.are_clot_time_params_initialised(CT_params_initial)
        
        assert initialised, 'ERROR: clot time analysis parameters not initialised.'
        
        verdict = self.run_inr_sequence_with_ohct(
            DIGIPOT_VALUES, LOWER_INR_TIMES, WHOLE_BLOOD_FILTER)
        
        self.complete_to_end()

        assert verdict, 'INR failed to generate result'
        
        params_changed = self.are_clot_time_params_changed(CT_params_initial, CT_params_after_test)
        
        assert params_changed, 'ERROR: clot time analysis parameters not populated after test.'
        
        self.logging.info(
            '*** Test Complete: Verifying SRS-4513 - clot time analysis parameters re-initialised.')
