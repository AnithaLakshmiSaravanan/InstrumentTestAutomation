"""
Test for D-Dimer assay high percentage threshold validation.

This test validates that the system correctly selects the high sensitivity assay result
when the range assay average is less than the range threshold parameter, or
when the maximum difference between range assay values is exceeded.

Reference: S-RD-DOUT-00141 D-dimer Assay Proc Spec.
"""

from __future__ import absolute_import
from framework.assay_general.constants import WHOLE_BLOOD_FILTER, ERROR_CODE_MAX_DIFF_EXCEEDED
from framework.immuno.base_test_ddimer import BaseTestDDimer

DDIMER_QUANT_HIGH_PERCENT = 'ddimer_binaries/assay_processing_lcfs/Master_DDIMER_1000243_quant_thresh_percent_high_percentage.lct'
DDIMER_QUANT_HIGH_PERCENT_ERROR = 'ddimer_binaries/assay_processing_lcfs/Master_DDIMER_1000243_quant_thresh_percent_high_percentage_error.lct'

HIGH_SENSITIVITY_ASSAY = [0, 1]  # Corresponds to Assay 2 and Assay 3
RANGE_ASSAY = [0]  # Corresponds to Assay 2

class TestDDIMERQuantHighPercent(BaseTestDDimer):

    @classmethod
    def setup_class(cls) :
        pass  # The normal setup procedure will be performed for every test

    @classmethod
    def teardown_class(cls) :
        pass  # the normal teardown procedure will be performed for every test

    def setup(self) :
        """ Setup lot files on instrument.
        We use the same script file in each case. Need to paused between sending each file to ensure the operation is
        complete.
        """
        super(TestDDIMERQuantHighPercent, self).setup_class(nfc_tag='', nfc_fail_hard=False)
        super(TestDDIMERQuantHighPercent, self).setup()

    def teardown(self) :
        """ Delete lot files from instrument.
        """
        super(TestDDIMERQuantHighPercent, self).teardown_class()


    def test_DDIMER_quant_high_percentage(self) :
        """
           Validates high sensitivity percentage threshold behavior in D-Dimer assay.

           This test verifies that the high sensitivity result is correctly selected
           when the range assay average is below its threshold or when the maximum
           difference between range assay values is exceeded.

           Raises:
               AssertionError: If lot file programming fails, if the D-Dimer sequence
                               doesn't generate a result, if the high sensitivity
                               result is not chosen, or if the final result validation fails.
           """

        assert self.overwrite_and_program_new_lot_file(lct_file_path=
                                                       DDIMER_QUANT_HIGH_PERCENT),'FAIL: Error programming new tag.'

        self.logging.info('*** Test Start: DDIMER simulated system test - High Sensitivity Percentage.')

        self.ddimer_setup_no_patient_details(sample='Capillary', ohct_filter=WHOLE_BLOOD_FILTER)

        verdict, _ = self.run_ddimer_sequence_and_get_optical_values()

        self.complete_to_end()

        assert verdict, 'FAIL: DDIMER failed to generate result - Check if QOS is negative.'

        compensated_values = self.get_compensated_ddimer_assay_values()

        range_assay_result, range_calibrated_signals = self.calculate_average_of_signals(
            compensated_values, RANGE_ASSAY)

        self.logging.info(f"Optical signals used in Range Assay Average : {range_calibrated_signals}")

        high_assay_result, high_calibrated_signals = self.calculate_average_of_signals(
            compensated_values, HIGH_SENSITIVITY_ASSAY)

        self.logging.info(f"Optical signals used in High Sensitivity Assay Average : {high_calibrated_signals}")

        lot_file_quant_thresh_with_percent_check_values = self.get_quant_result_thresh_with_percent_check_block_values_from_lotfile(result_index_number=2)

        final_result = self.get_final_ddimer_result_from_TR()

        self.logging.info(final_result)

        result, final_result_chosen = self.verify_thresh_with_percent_check_block_high_percentage_result(
            lot_file_thresh_block_vals=lot_file_quant_thresh_with_percent_check_values,
            high_optical_signals=high_calibrated_signals,
            high_assay_result=high_assay_result,
            range_assay_result=range_assay_result)

        assert result, 'FAIL: Did not choose High Sensitivity Percentage.'

        assert self.verify_final_test_result(final_result_chosen, final_result), 'FAIL: Wrong final result chosen'

        self.logging.info('*** Test Complete: DDIMER simulated system test - High Sensitivity Percentage.')


    def test_DDIMER_quant_high_percentage_error(self) :
        """
         Validates error handling for high sensitivity percentage threshold in D-Dimer assay.

         This test ensures that an error is displayed when the high sensitivity average
         exceeds the maximum allowed percentage difference.

         Raises:
             AssertionError: If lot file programming fails, if the D-Dimer sequence
                             doesn't generate a result, if the expected error isn't
                             generated, or if the error code validation fails.
         """
        assert self.overwrite_and_program_new_lot_file(lct_file_path=
                                                       DDIMER_QUANT_HIGH_PERCENT_ERROR),'FAIL: Error programming new tag.'

        self.logging.info('*** Test Start: DDIMER simulated system test - High Sensitivity Percentage - Error.')

        self.ddimer_setup_no_patient_details(sample='Capillary', ohct_filter=WHOLE_BLOOD_FILTER)

        verdict = self.run_ddimer_sequence()

        maximum_diff_error = self.catch_thresh_maximum_difference_exceeded_error()

        self.complete_to_end()

        assert verdict, 'FAIL: DDIMER failed to generate a result - Check if QOS is negative.'

        assert maximum_diff_error, 'FAIL: Failed to generate Maximum difference exceeded error.'

        error_code = self.get_error_code_from_tr(block_number=1)

        assert (error_code == ERROR_CODE_MAX_DIFF_EXCEEDED), 'FAIL: Error code not generated - Test should have Error.'

        self.logging.info('*** Test Complete: DDIMER simulated system test - High Sensitivity Percentage - Error.')

