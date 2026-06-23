'''
Created on 30th April 2020

Test for COVID Serology assay - Using Capillary sample type.

This test verifies that the instrument checks that the result from the
Control assay is within the limits specified in the Lot Calibration File and 
aborts the test and show an error If the calibrated Control assay result is
not within the limits specified in the Lot Calibration File.


The lot file for this has modified control threshold limits modified under
Lot Specific information > Control Assay Threshold Parameters >
High limit from 50 000 to 2000

Ref: S-RD-DOUT-00230 SARS-CoV-2 Ab Assay Proc Spec

@author: TP
'''

from __future__ import absolute_import
from framework.assay_general.constants import WHOLE_BLOOD_FILTER, SCRIPT_COMPLETE
from framework.immuno.base_test_covid_sero import BaseTestCovidSero
from framework.immuno.immuno_constants import (ERROR_TEST_CONTROL_FAIL, ERROR, QOS_OK_MESSAGE)


COVID_CTRL_ASSAY_LIMITS_MOD_FILE1 = "covid_binaries/covid_sero/Master_Covid_Sero_1000243_ctrl_thresh_limits_mod.lct"


class TestCovidSeroControlAssayOutOfRange(BaseTestCovidSero):

    
    def run_covid_sequence_and_catch_threshold_error(self):

        self.covid_prepare_strip_for_wet_scan()
        
        self._turn_on_covid_sample_leds()
            
        self.wait_for_serial_output(QOS_OK_MESSAGE,
                                    test_step=False,
                                    timeout=60)

        self.wait_for_serial_output(SCRIPT_COMPLETE,
                                    timeout=90,
                                    error_condition=ERROR)
        
        result = self.wait_for_serial_output(ERROR_TEST_CONTROL_FAIL,
                                             test_step=False,
                                             timeout=10)
        
        return result
    

    def test_Covid_Sero_control_assay_out_of_range(self):
        '''Covid serology simulated system test.

        This test steps through the serology process to the point of
        comparing the final result from channel 4 (identified as 0
        in the script and channel 1 in the lot file) to the on-board
        control assay.

        The Test requires an instrumented device and strip.

        The strip detect sample detect and fluid detect points are controlled
        via the Pi breakout, the Strip used has a scanned image of the strip
        for edge detect and a barcode for the read.

        The UI is driven via the console touch command.

        This test could be read as::

            Given the UUT is ready to measure serology
            When a sample is applied
            When the door is closed 
            When the fluid detects are triggered 
            When a suitable illumination profile is given
            When the optical signal has been measured
            Then the final result from channel 3 is compared
            to the on-board control assay and the instrument
            throws an error and aborts the test when it is
            out of range.

        .. note:: This test does not validate the actual result it merely
                  registers that a result was returned.

        '''
        # Copy the appropriate Lot file from those available.
        assert self.overwrite_and_program_new_lot_file(
            lct_file_path=COVID_CTRL_ASSAY_LIMITS_MOD_FILE1), 'Error programming new tag.'
        
        self.logging.info(
            '*** Test Start: Covid serology simulated system test - Control Assay out of range.')

        self.covid_sero_setup_no_patient_details(sample='Capillary', ohct_filter=WHOLE_BLOOD_FILTER)
        
        verdict = self.run_covid_sequence_and_catch_threshold_error()
        
        self.clear_error_and_complete_to_end()

        assert verdict, 'COVID failed to generate result - Check if QOS is negative.'
        
        self.logging.info(
            '*** Test Complete: Covid serology simulated system test - Control Assay out of range.')

