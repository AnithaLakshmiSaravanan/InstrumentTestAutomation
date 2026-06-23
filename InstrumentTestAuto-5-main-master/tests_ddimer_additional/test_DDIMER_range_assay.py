"""
Test for DDimer assay quantitative thresholding block - Using Capillary sample type.
This test verifies that when the range assay average is greater than or equal to the range threshold parameter,
the range sensitivity assay result is chosen. It also checks if an error is raised when the maximum difference between
the range assay average and the assays used to form the range assay average is exceeded.

Ref: S-RD-DOUT-00141 D-dimer Assay Proc Spec.
"""

from __future__ import absolute_import
from framework.assay_general.constants import WHOLE_BLOOD_FILTER, ERROR_CODE_QUANT_RANGE_MAX_DIFF_EXCEEDED
from framework.GPIO.servo_driver import set_OHCT_position
from framework.immuno.base_test_ddimer import BaseTestDDimer
from framework.immuno.immuno_constants import (LED_AS_WHITE_VALUE_0, LED_AS_WHITE_VALUE_1,
                                               LED_AS_WHITE_VALUE_2, LED_AS_WHITE_VALUE_3,
                                               ERROR_THRESHOLD_RANGE_SENSITIVITY_MAX_DIFF_EXCEEDED)

DDIMER_THRESH_BLOCK_RANGE = 'ddimer_binaries/assay_processing_lcfs/Master_DDimer_1000243_range_sensitivity.lct'
DDIMER_THRESH_BLOCK_RANGE_ERROR = 'ddimer_binaries/assay_processing_lcfs/Master_DDimer_1000243_range_sensitivity_error.lct'

HIGH_SENSITIVITY_ASSAY = [0] # Corresponds to assay 2
RANGE_ASSAY = [0, 1] # Corresponds to assay 2 and 3

RISE = 5
DROP = 5

# Modify on strip LEDs intensity so that one channel has a higher optical
# signal than the other 3 channels.
LED_VARYING_INTENSITY_HIGH = [LED_AS_WHITE_VALUE_0+RISE, LED_AS_WHITE_VALUE_1,
                              LED_AS_WHITE_VALUE_2, LED_AS_WHITE_VALUE_3]

# Modify on strip LEDs intensity so that one channel has a lower optical
# signal than the other 3 channels.
LED_VARYING_INTENSITY_LOW = [LED_AS_WHITE_VALUE_0-DROP, LED_AS_WHITE_VALUE_1,
                             LED_AS_WHITE_VALUE_2, LED_AS_WHITE_VALUE_3]

class TestDDimerRangeAssay(BaseTestDDimer):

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
        super(TestDDimerRangeAssay, self).setup_class(nfc_tag='', nfc_fail_hard=False)
        super(TestDDimerRangeAssay, self).setup()
            

    def teardown(self):
        """ Delete lot files from instrument.
        """
        super(TestDDimerRangeAssay, self).teardown_class()
        
        
    def verify_quant_thresh_block_range_result(self, lot_file_thresh_block_vals,
                                               range_optical_signals, range_assay_result,
                                               high_assay_result):
        """
            Verifies if the range assay result should be chosen based on threshold and maximum difference criteria.

            The method checks if the range assay result is greater than or equal to the specified threshold.
            If so, it validates that the difference between each optical signal and the range assay result
            is less than the allowed maximum difference. If all conditions are met, the range assay result is chosen.

            Returns:
                tuple: (range_assay_chosen (bool), result (float))
                    range_assay_chosen: True if the range assay result is selected, False otherwise.
                    result: The chosen result value (range assay result if selected, otherwise 0).
            """
        
        range_assay_chosen = False
        result = 0
        
        range_thresh = lot_file_thresh_block_vals[0]
        max_diff_range = lot_file_thresh_block_vals[2]
        
        range_assay_result = round(range_assay_result, 3)
        high_assay_result = round(high_assay_result, 3)

        self.logging.info(f"Range Assay Result from Test : {range_assay_result}")
        self.logging.info(f"High Assay Result from Test : {high_assay_result}")

        if range_assay_result >= range_thresh:
            for val in range_optical_signals:
                diff_in_high = abs(val - range_assay_result)
                if diff_in_high < max_diff_range:
                    range_assay_chosen = True
                    result = range_assay_result
                    self.logging.info(f"Range Assay Average Used as Result : {result}")
                else:
                    self.logging.error('ERROR: Assays are over max difference value.')
        else:
            self.logging.error('Was supposed to choose Range Assay')
        
        return range_assay_chosen, result
    
    
    def catch_range_sensitivity_maximum_difference_error(self):
        """
            Waits for the range sensitivity maximum difference exceeded error during the DDIMER test.

            This method monitors the serial output for the specific error indicating that the maximum allowed
            difference for range sensitivity has been exceeded. It then performs necessary hardware cleanup.

            Returns:
                bool: True if the error was detected within the timeout, False otherwise.
            """
        test_complete_with_error = self.wait_for_serial_output(ERROR_THRESHOLD_RANGE_SENSITIVITY_MAX_DIFF_EXCEEDED,
                                                               timeout=60,
                                                               test_step=False)
        
        set_OHCT_position(1)
        self._turn_off_sample_leds()

        return test_complete_with_error
        
    
    def test_DDIMER_thresh_block_range_assay(self):
        """
            Execute DDIMER system test for range thresholding block scenario.

            Validates that the range assay average result is correctly selected when:
                1. The range assay average is greater than or equal to the range threshold parameter.
                2. The maximum difference between range assay values is within the allowed limit.

            Steps:
                - Program the instrument with the appropriate lot file.
                - Prepare the instrument and apply a capillary sample.
                - Run the DDIMER sequence and validate the result selection logic.

            Raises:
                AssertionError: If the lot file programming fails, the range assay result is not chosen,
                or if the final result validation fails.
            """
        assert self.overwrite_and_program_new_lot_file(lct_file_path=DDIMER_THRESH_BLOCK_RANGE,
                                                        ),'FAIL: Error programming new tag.'

        self.logging.info('*** Test Start: DDIMER simulated system test - Range Assay.')
        
        self.ddimer_setup_no_patient_details(sample='Capillary', ohct_filter=WHOLE_BLOOD_FILTER)

        verdict = self.run_ddimer_sequence_with_varying_leds(LED_VARYING_INTENSITY_LOW)

        self.complete_to_end()

        assert verdict, 'FAIL: D-Dimer failed to generate result - Check if QOS is negative.'
        
        compensated_values = self.get_compensated_ddimer_assay_values()

        high_assay_result, high_calibrated_signals = self.calculate_average_of_signals(compensated_values,
                                                                                       HIGH_SENSITIVITY_ASSAY)

        self.logging.info(f"Optical signals used in High Sensitivity Assay Average : {high_calibrated_signals}")
        
        range_assay_result, range_calibrated_signals = self.calculate_average_of_signals(compensated_values,
                                                                                         RANGE_ASSAY)

        self.logging.info(f"Optical signals used in Range Assay Average : {range_calibrated_signals}")
        
        lot_file_quant_thresh_block = self.get_quant_thresh_block_values()
        
        final_result = self.get_final_ddimer_result_from_TR()
        
        result, final_result_chosen = self.verify_quant_thresh_block_range_result(lot_file_quant_thresh_block,
                                                                                  range_calibrated_signals,
                                                                                  range_assay_result,
                                                                                  high_assay_result)
        
        assert result, 'FAIL: Did not choose Range Assay Average as result.'
        
        assert self.verify_final_test_result(final_result_chosen, final_result), 'FAIL: Wrong final result chosen'
            
        self.logging.info('*** Test Complete: DDIMER simulated system test - Range Assay.')
        
        
    def test_DDIMER_thresh_block_range_assay_error(self):
        """
            Execute DDIMER system test for range thresholding block error scenario.

            Validates that an error is correctly generated when:
                1. The range assay average exceeds the maximum allowed difference between range assay values.

            Steps:
                - Program the instrument with the error-specific lot file.
                - Prepare the instrument and apply a capillary sample.
                - Run the DDIMER sequence with varying LED intensities to trigger the error.
                - Verify that the maximum difference exceeded error is generated and handled.

            Raises:
                AssertionError: If the lot file programming fails, the error is not generated,
                or if the error code validation fails.
            """
        # Copy the appropriate Lot file from those available.
        assert self.overwrite_and_program_new_lot_file(lct_file_path =DDIMER_THRESH_BLOCK_RANGE_ERROR
                                                       ), 'FAIL: Error programming new tag.'
        
        self.logging.info('*** Test Start: DDIMER simulated system test - Range Assay - Error.')
        
        self.ddimer_setup_no_patient_details(sample='Capillary', ohct_filter=WHOLE_BLOOD_FILTER)

        verdict = self.run_ddimer_sequence_with_varying_leds(LED_VARYING_INTENSITY_HIGH)

        maximum_diff_error = self.catch_range_sensitivity_maximum_difference_error()

        assert maximum_diff_error, 'FAIL: Failed to generate Maximum difference exceeded error.'

        self.complete_to_end()

        assert verdict, 'FAIL: D-Dimer failed to generate a result.'
        
        error_code = self.verify_quant_thresholding_error_code_from_TR()
        
        assert (error_code == ERROR_CODE_QUANT_RANGE_MAX_DIFF_EXCEEDED), 'ERROR: ERROR: Error code not generated - Expected test result to contain Error.'
            
        self.logging.info('*** Test Complete: DDIMER simulated system test - Range Assay - Error.')


