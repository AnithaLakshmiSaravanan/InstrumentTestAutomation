'''

Test for DDIMER assay qualitative thresholding block with percentage - Using Capillary sample type.
This test is verifying both Range Assay Absolute test case and Range Assay Absolute Error test case.


Ref: S-RD-DOUT-00141 D-dimer Assay Proc Spec.

'''

from __future__ import absolute_import
from framework.assay_general.constants import WHOLE_BLOOD_FILTER, ERROR_CODE_MAX_DIFF_EXCEEDED
from framework.immuno.base_test_ddimer import BaseTestDDimer
from framework.immuno.immuno_constants import DDIMER_HEADER_FILE

DDIMER_QUANT_RANGE_ABSOLUTE_FILE1 = 'ddimer_binaries/Master_DDIMER_1000243_quant_thresh_percent_range_absolute_file1.bin'
DDIMER_QUANT_RANGE_ABSOLUTE_ERROR_FILE1 = 'ddimer_binaries/Master_DDIMER_1000243_quant_thresh_percent_range_absolute_error_file1.bin'

RANGE_ASSAY = [0, 1]  # Corresponds to Assay 2 and Assay 3
HIGH_SENSITIVITY_ASSAY = [0]  # Corresponds to Assay 2


class TestDDIMERQuantRangeAbsolute(BaseTestDDimer):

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
        super(TestDDIMERQuantRangeAbsolute, self).setup_class(nfc_tag='', nfc_fail_hard=False)
        super(TestDDIMERQuantRangeAbsolute, self).setup()


    def teardown(self):
        """ Delete lot files from instrument.
        """
        super(TestDDIMERQuantRangeAbsolute, self).teardown_class()


    def test_DDIMER_quant_range_absolute(self):
        '''DDIMER simulated system test.

        This test steps through the process to the point of
        getting a result on screen.

        The Test requires an instrumented device and strip.

        The strip detect sample detect and fluid detect points are controlled
        via the Pi breakout, the Strip used has a scanned image of the strip
        for edge detect and a barcode for the read.

        The UI is driven via the console touch command.

        This test could be read as::

            Given the UUT is ready to measure DDimer
            When a sample is applied
            When the door is closed
            When the fluid detects are triggered
            When a suitable illumination profile is given
            Then an appropriate DDIMER result is displayed
            and is the range assay average result.

        .. note:: This test does not validate the actual result it merely
                  registers that a result was returned.


        '''
        # Copy the appropriate Lot file from those available.
        assert self.overwrite_and_program_new_lot_file(DDIMER_HEADER_FILE,
                                                       DDIMER_QUANT_RANGE_ABSOLUTE_FILE1),'FAIL: Error programming new tag.'

        self.logging.info('*** Test Start: DDIMER simulated system test - Range Assay Absolute.')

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

        result, final_result_chosen = self.verify_thresh_with_percent_check_block_range_absolute_result(
            lot_file_thresh_block_vals=lot_file_quant_thresh_with_percent_check_values,
            range_optical_signals=range_calibrated_signals,
            high_assay_result=high_assay_result,
            range_assay_result=range_assay_result)

        assert result, 'FAIL: Did not choose Range Sensitivity Assay Absolute.'

        assert self.verify_final_test_result(final_result_chosen, final_result), 'FAIL: Wrong final result chosen'

        self.logging.info('*** Test Complete: DDIMER simulated system test - Test Thresh Block Range Assay Absolute.')


    def test_DDIMER_quant_range_absolute_error(self):
        '''DDIMER simulated system test.

        This test steps through the process to the point of
        getting a result on screen.

        The Test requires an instrumented device and strip.

        The strip detect sample detect and fluid detect points are controlled
        via the Pi breakout, the Strip used has a scanned image of the strip
        for edge detect and a barcode for the read.

        The UI is driven via the console touch command.

        This test could be read as::

            Given the UUT is ready to measure DDimer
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
        assert self.overwrite_and_program_new_lot_file(DDIMER_HEADER_FILE,
                                                       DDIMER_QUANT_RANGE_ABSOLUTE_ERROR_FILE1),'FAIL: Error programming new tag.'

        self.logging.info('*** Test Start: DDIMER simulated system test - Range Assay Absolute - Error.')

        self.ddimer_setup_no_patient_details(sample='Capillary', ohct_filter=WHOLE_BLOOD_FILTER)

        verdict = self.run_ddimer_sequence()

        maximum_diff_error = self.catch_thresh_maximum_difference_exceeded_error()

        self.complete_to_end()

        assert verdict, 'FAIL: DDIMER failed to generate a result - Check if QOS is negative.'

        assert maximum_diff_error, 'FAIL: Failed to generate Maximum difference exceeded error.'

        error_code = self.get_error_code_from_tr(block_number=1)

        assert (error_code == ERROR_CODE_MAX_DIFF_EXCEEDED),'FAIL: Error code not generated - Test should have Error.'

        self.logging.info('*** Test Complete: DDIMER simulated system test - Range Assay Absolute - Error.')
