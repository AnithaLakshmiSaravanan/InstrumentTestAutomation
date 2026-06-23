"""
System test for D-Dimer assay high sensitivity threshold validation.

This test validates that the system correctly selects the high sensitivity assay result
when the range assay average is less than the threshold, and ensures proper error handling
when the maximum difference is exceeded.

Reference: S-RD-DOUT-00141 D-dimer Assay Proc Spec.
"""


from __future__ import absolute_import
from framework.assay_general.constants import WHOLE_BLOOD_FILTER, ERROR_CODE_QUANT_HIGH_MAX_DIFF_EXCEEDED
from framework.GPIO.servo_driver import set_OHCT_position
from framework.immuno.base_test_ddimer import BaseTestDDimer
from framework.immuno.immuno_constants import (LED_AS_WHITE_VALUE_0, LED_AS_WHITE_VALUE_1,
                                               LED_AS_WHITE_VALUE_2, LED_AS_WHITE_VALUE_3,
                                               ERROR_THRESHOLD_HIGH_SENSITIVITY_MAX_DIFF_EXCEEDED)

DDIMER_THRESH_BLOCK_HIGH_SENSITIVITY = 'ddimer_binaries/assay_processing_lcfs/Master_DDimer_1000243_high_sensitivity.lct'
DDIMER_THRESH_BLOCK_HIGH_SENSITIVITY_ERROR = 'ddimer_binaries/assay_processing_lcfs/Master_DDimer_1000243_high_sensitivity_error.lct'

RANGE_ASSAY = [0] # Corresponds to assay 2
HIGH_SENSITIVITY_ASSAY = [0, 1] # Corresponds to assay 2 and 3

RISE = 5
DROP = 5

# Modify on strip LEDs intensity so that one channel has a higher optical
# signal than the other 3 channels.
LED_VARYING_INTENSITY_HIGH = [LED_AS_WHITE_VALUE_0+RISE, LED_AS_WHITE_VALUE_1,
                              LED_AS_WHITE_VALUE_2, LED_AS_WHITE_VALUE_3]

# Modify on strip LEDs intensity so that one channel has a lower optical
# signal than the other 3 channels
LED_VARYING_INTENSITY_LOW = [LED_AS_WHITE_VALUE_0-DROP, LED_AS_WHITE_VALUE_1,
                             LED_AS_WHITE_VALUE_2, LED_AS_WHITE_VALUE_3]


class TestDDimerHighSensitivityAssay(BaseTestDDimer):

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
        super(TestDDimerHighSensitivityAssay, self).setup_class(nfc_tag='', nfc_fail_hard=False)
        super(TestDDimerHighSensitivityAssay, self).setup()


    def teardown(self):
        """ Delete lot files from instrument.
        """
        super(TestDDimerHighSensitivityAssay, self).teardown_class()


    def verify_quant_thresh_block_high_result(self, lot_file_thresh_block_vals,
                                              high_optical_signals, high_assay_result,
                                              range_assay_result):
        """
        Verifies if the high sensitivity assay result should be chosen based on threshold and maximum difference criteria.

        This method checks if the range assay result is below the specified threshold.
        If so, it validates that the difference between each high sensitivity optical
        signal and the high assay result is within the allowed maximum difference.

        Returns:
            tuple: (high_sensitivity_assay_chosen (bool), result (float))
                high_sensitivity_assay_chosen: True if the high sensitivity assay result is selected, False otherwise.
                result: The chosen result value (high assay result if selected, otherwise 0).
        """

        high_sensitivity_assay_chosen = False
        result = 0

        range_thresh = lot_file_thresh_block_vals[0]
        max_diff_high = lot_file_thresh_block_vals[1]

        range_assay_result = round(range_assay_result, 3)
        high_assay_result = round(high_assay_result, 3)

        self.logging.info(f'Range Assay Result from Test: {range_assay_result}')
        self.logging.info(f'High Assay Result from Test: {high_assay_result}')

        if range_assay_result < range_thresh:
            for val in high_optical_signals:
                diff_in_high = abs(val - high_assay_result)
                if diff_in_high < max_diff_high:
                    high_sensitivity_assay_chosen = True
                    result = high_assay_result
                    self.logging.info(f'High Sensitivity Average Used as Result: {result}')
                else:
                    self.logging.error('ERROR: Assays are over max difference value.')
        else:
            self.logging.error('Was supposed to choose High Sensitivity Assay')

        return high_sensitivity_assay_chosen, result


    def catch_high_sensitivity_maximum_difference_error(self):
        """
        Waits for the high sensitivity maximum difference exceeded error.

        This method monitors the serial output for the specific error indicating
        that the maximum allowed difference for high sensitivity has been exceeded.
        It then performs necessary hardware cleanup.

        Returns:
            bool: True if the error was detected within the timeout, False otherwise.
        """

        test_complete_with_error = self.wait_for_serial_output(ERROR_THRESHOLD_HIGH_SENSITIVITY_MAX_DIFF_EXCEEDED,
                                                               timeout=60,
                                                               test_step=False)

        set_OHCT_position(1)
        self._turn_off_sample_leds()

        return test_complete_with_error


    def test_DDIMER_thresh_block_high_sensitivity(self):
        """
        Validates high sensitivity threshold behavior in D-Dimer assay.

        This test verifies that the high sensitivity assay result is correctly
        chosen when the range assay average is below the threshold and its
        constituent assay values are within the allowed maximum difference.

        Raises:
            AssertionError: If lot programming fails, result generation fails,
                            if the high sensitivity result is not chosen, or
                            if the final result validation fails.
        """
        # Copy the appropriate Lot file from those available.
        assert self.overwrite_and_program_new_lot_file(lct_file_path = DDIMER_THRESH_BLOCK_HIGH_SENSITIVITY
                                                       ),'Error programming new tag.'

        self.logging.info('*** Test Start: DDIMER simulated system test - High Sensitivity Assay.')

        self.ddimer_setup_no_patient_details(sample='Capillary', ohct_filter=WHOLE_BLOOD_FILTER)

        verdict = self.run_ddimer_sequence_with_varying_leds(LED_VARYING_INTENSITY_LOW)

        self.complete_to_end()

        assert verdict, 'FAIL: D-Dimer failed to generate result - Check if QOS is negative.'

        compensated_values = self.get_compensated_ddimer_assay_values()

        high_assay_result, high_calibrated_signals = self.calculate_average_of_signals(compensated_values,
                                                                                       HIGH_SENSITIVITY_ASSAY)
        self.logging.info(f"Optical signals used in High Sensitivity Assay Average : {high_calibrated_signals}")

        range_assay_result, range_optical_signals = self.calculate_average_of_signals(compensated_values, RANGE_ASSAY)

        self.logging.info(f"Optical signals used in Range Assay Average : {range_optical_signals}")

        lot_file_quant_thresh_block = self.get_quant_thresh_block_values()

        final_result = self.get_final_ddimer_result_from_TR()

        result, final_result_chosen = self.verify_quant_thresh_block_high_result(lot_file_quant_thresh_block,
                                                                                 high_calibrated_signals,
                                                                                 high_assay_result,
                                                                                 range_assay_result)

        assert result, 'FAIL: Did not choose High Sensitivity Assay Average as result.'

        assert self.verify_final_test_result(final_result_chosen, final_result), 'FAIL: Wrong final result chosen'

        self.logging.info('*** Test Complete: DDIMER simulated system test - High Sensitivity Assay.')



    def test_DDIMER_thresh_block_high_sensitivity_error(self):
        """
        Validates error generation when high sensitivity maximum difference is exceeded.

        This test ensures that an error is displayed when the high sensitivity average
        exceeds the maximum allowed difference compared to its constituent assays.

        Raises:
            AssertionError: If lot programming fails, result generation fails,
                            error is not generated, or error code validation fails.
        """
        # Copy the appropriate Lot file from those available.
        assert self.overwrite_and_program_new_lot_file(lct_file_path = DDIMER_THRESH_BLOCK_HIGH_SENSITIVITY_ERROR
                                                       ), 'FAIL: Error programming new tag.'

        self.logging.info('*** Test Start: DDIMER simulated system test - High Sensitivity Assay - Error.')

        self.ddimer_setup_no_patient_details(sample='Capillary', ohct_filter=WHOLE_BLOOD_FILTER)

        verdict = self.run_ddimer_sequence_with_varying_leds(LED_VARYING_INTENSITY_HIGH)

        maximum_diff_error = self.catch_high_sensitivity_maximum_difference_error()

        self.complete_to_end()

        assert verdict, 'FAIL: D-Dimer failed to generate a result.'

        assert maximum_diff_error, 'FAIL: Failed to generate Maximum difference exceeded error.'

        error_code = self.verify_quant_thresholding_error_code_from_TR()

        assert (error_code == ERROR_CODE_QUANT_HIGH_MAX_DIFF_EXCEEDED),'FAIL: Error code not generated - Expected test result to contain Error.'

        self.logging.info('*** Test Complete: DDIMER simulated system test - High Sensitivity Assay - Error.')

