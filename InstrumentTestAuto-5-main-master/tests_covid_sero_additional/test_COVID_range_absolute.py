'''
Created on 24th April 2020

Test for COVID assay qualitative thresholding block with percentage - Using Capillary sample type.
This test is verifying both Range Assay Absolute test case and Range Assay Absolute Error test case.

RANGE_THRESHOLD = 0
MAX_ABSOLUTE = 10000
SWITCHOVER_LIMIT = 1000000

Ref: S-RD-DOUT-00230 SARS-CoV-2 Ab Assay Proc Spec

@author: TP
'''

from __future__ import absolute_import
from framework.assay_general.constants import WHOLE_BLOOD_FILTER, ERROR_CODE_MAX_DIFF_EXCEEDED
from framework.immuno.base_test_covid_sero import BaseTestCovidSero
from framework.immuno.immuno_calculations import TestQOSCalculations
from framework.immuno.immuno_constants import (LED_AS_COVID_WHITE_VALUE_0, LED_AS_COVID_LOW_WHITE_VALUE_1, 
                                               LED_AS_COVID_WHITE_VALUE_2, LED_AS_COVID_WHITE_VALUE_3,
                                               COVID_SERO_HEADER_FILE)

COVID_THRESH_BLOCK_RANGE_ABSOLUTE_FILE1 = 'covid_binaries/covid_sero/Master_Covid_Sero_1000243_range_absolute.lct'

RANGE_ASSAY = [0, 1, 2] # Corresponds to Assay 2, Assay 3 and Assay 4
HIGH_SENSITIVITY_ASSAY = [0, 1]  # Corresponds to Assay 2 and Assay 3

LED_AS_COVID_LOW_WHITE_VALUE_1_SHIFT = LED_AS_COVID_LOW_WHITE_VALUE_1 - 3

LED_VARYING_INTENSITY = [LED_AS_COVID_WHITE_VALUE_0, LED_AS_COVID_LOW_WHITE_VALUE_1_SHIFT,
                         LED_AS_COVID_WHITE_VALUE_2, LED_AS_COVID_WHITE_VALUE_3]


class TestCovidThreshRangeAbsolute(BaseTestCovidSero):
    
    TQOSC = TestQOSCalculations()

    @classmethod
    def setup_class(cls):
        pass  # The normal setup procedure will be performed for every test
    
    @classmethod
    def teardown_class(cls):
        pass  # the normal teardown procedure will be performed for every test
    
    
    def setup(self):
        """ Setup lot files on instrument.
        We use the same script file in each case. Need to paused between sending each file to ensure the operation is
        complete.
        """
        super(TestCovidThreshRangeAbsolute, self).setup_class(nfc_tag='', nfc_fail_hard=False)
        super(TestCovidThreshRangeAbsolute, self).setup()
            

    def teardown(self):
        """ Delete lot files from instrument.
        """
        super(TestCovidThreshRangeAbsolute, self).teardown_class()
        
        
    def verify_thresh_block_range_absolute_result(
            self, lot_file_thresh_block_vals,  range_optical_signals,
            thresh_val_results, range_assay_result, high_assay_result):
        
        range_assay_absolute_true = False
        result = 0
        
        range_thresh = lot_file_thresh_block_vals[0]
        max_absolute_diff_range = lot_file_thresh_block_vals[2]
        switchover_range = lot_file_thresh_block_vals[3]
        
        range_sensitivity_avg = thresh_val_results[0]
        high_sensitivity_avg = thresh_val_results[1]
        
        range_assay_result = round(range_assay_result, 3)
        high_assay_result = round(high_assay_result, 3)
        
        self.logging.info('Range Assay Result from Test: {} and UUT: {}'\
                          .format(range_assay_result, range_sensitivity_avg))
        self.logging.info('High Assay Result from Test: {} and UUT: {}'\
                          .format(high_assay_result, high_sensitivity_avg))
        
        if (range_sensitivity_avg == range_assay_result) and (high_sensitivity_avg == high_assay_result):
            if range_assay_result >= range_thresh:
                if range_assay_result < switchover_range:
                    for val in range_optical_signals:
                        diff_in_range = abs(val - range_sensitivity_avg)
                        if diff_in_range < max_absolute_diff_range:
                            range_assay_absolute_true = True
                            result = range_sensitivity_avg
                            self.logging.info('Range Sensitivity Average Used as Result: {}'\
                                              .format(range_sensitivity_avg))
                else:
                    self.logging.error('Was supposed to choose Absolute')
            else:
                self.logging.error('Was supposed to choose Range Assay')
        
        return range_assay_absolute_true, round(result, 3)

    
    def test_Covid_Sero_thresh_block_range_absolute(self):
        '''Covid serology simulated system test.

        This test steps through the serology process to the point of
        getting a result on screen.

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
            Then an appropriate COVID result is displayed
            and is the range assay average result.

        .. note:: This test does not validate the actual result it merely
                  registers that a result was returned.


        '''
        # Copy the appropriate Lot file from those available.
        assert self.overwrite_and_program_new_lot_file(
            lct_file_path=COVID_THRESH_BLOCK_RANGE_ABSOLUTE_FILE1), 'Error programming new tag.'

        self.logging.info(
            '*** Test Start: Covid serology simulated system test - Range Assay Absolute.')
        
        self.covid_sero_setup_no_patient_details(sample='Capillary', ohct_filter=WHOLE_BLOOD_FILTER)

        verdict, _, thresh_val_list = self.run_covid_sequence_and_get_optical_values()
        
        self.complete_to_end()

        assert verdict, 'COVID failed to generate result - Check if QOS is negative.'
        
        calibrated_values = self.get_calibrated_covid_sero_assay_values()
        
        range_assay_result, range_calibrated_signals = self.calculate_average_of_signals(
            calibrated_values, RANGE_ASSAY)
        
        self.logging.info('Optical signals used in Range Assay Average: {}'.format(range_calibrated_signals))
        
        high_assay_result, high_calibrated_signals = self.calculate_average_of_signals(
            calibrated_values, HIGH_SENSITIVITY_ASSAY)
        
        self.logging.info('Optical signals used in High Sensitivity Assay Average: {}'.format(high_calibrated_signals))
        
        thresh_values = self.get_thresh_block_absolute_values(thresh_val_list)
        
        lot_file_thresh_block_range = self.get_thresh_block_range_values_from_lotfile()
        
        final_result = self.get_final_covid_result_from_TR()
        
        result, final_result_chosen = self.verify_thresh_block_range_absolute_result(
            lot_file_thresh_block_range, range_calibrated_signals, thresh_values, range_assay_result, high_assay_result)
        
        assert result, 'ERROR: Did not choose Range Sensitivity Assay Absolute.'
        
        assert self.verify_final_test_result(final_result_chosen, final_result), 'ERROR: Wrong final result chosen'
            
        self.logging.info(
            '*** Test Complete: Covid serology simulated system test - Test Thresh Block Range Assay Absolute.')
        
        
    def test_COVID_thresh_block_range_absolute_error(self):
        '''Covid serology simulated system test.

        This test steps through the serology process to the point of
        getting a result on screen.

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
            If the range assay average is more than max
            absolute difference from one of the assays
            used to form the range average then an error
            is displayed. 

        .. note:: This test does not validate the actual result it merely
                  registers that a result was returned.


        '''
        # Copy the appropriate Lot file from those available.
        assert self.overwrite_and_program_new_lot_file(
            COVID_SERO_HEADER_FILE, COVID_THRESH_BLOCK_RANGE_ABSOLUTE_FILE1),\
            'Error programming new tag.'
        self.power_on_uut()
        
        self.logging.info(
            '*** Test Start: Covid serology simulated system test - Range Assay Absolute - Error.')
        
        self.covid_sero_setup_no_patient_details(sample='Capillary', ohct_filter=WHOLE_BLOOD_FILTER)

        verdict = self.run_covid_sequence_with_varying_leds(LED_VARYING_INTENSITY)
        
        assert verdict, 'ERROR: COVID failed to generate a result - Check if QOS is negative.'
        
        maximum_diff_error = self.catch_maximum_difference_error()
        
        assert maximum_diff_error, 'ERROR: Failed to generate Maximum difference exceeded error.'
        
        self.complete_to_end()
        
        error_code = self.retrieve_thresholding_error_code_from_TR()
        
        assert (error_code == ERROR_CODE_MAX_DIFF_EXCEEDED),\
        'ERROR: Error code not generated - Test should have Error.'
            
        self.logging.info(
            '*** Test Complete: Covid serology simulated system test - Range Assay Absolute - Error.')

