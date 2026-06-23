
from __future__ import absolute_import
from framework.assay_general.constants import WHOLE_BLOOD_FILTER, ERROR_CODE_MAX_DIFF_EXCEEDED
from framework.immuno.base_test_covid_sero import BaseTestCovidSero
from framework.immuno.immuno_calculations import TestQOSCalculations
from framework.immuno.immuno_constants import (LED_AS_COVID_WHITE_VALUE_0, LED_AS_COVID_LOW_WHITE_VALUE_1,
                                               LED_AS_COVID_WHITE_VALUE_2, LED_AS_COVID_WHITE_VALUE_3,
                                               ERROR_THRESHOLD_MAX_DIFF_EXCEEDED)

COVID_THRESH_BLOCK_HIGH_ABSOLUTE_FILE1 = 'qual_thresh/qual_thresh_1000243_high_absolute.lct'

HIGH_SENSITIVITY_ASSAY = [0, 1, 2]  # Corresponds to Assay 2, Assay 3 and Assay 4
RANGE_ASSAY = [0, 1]  # Corresponds to Assay 2 and Assay 3

LED_AS_COVID_LOW_WHITE_VALUE_1_SHIFT = LED_AS_COVID_LOW_WHITE_VALUE_1 - 3

LED_VARYING_INTENSITY = [LED_AS_COVID_WHITE_VALUE_0, LED_AS_COVID_LOW_WHITE_VALUE_1_SHIFT,
                         LED_AS_COVID_WHITE_VALUE_2, LED_AS_COVID_WHITE_VALUE_3]


class TestCovidThreshHighAbsolute(BaseTestCovidSero):
    TQOSC = TestQOSCalculations()

    @classmethod
    def setup_class(cls):
        pass  # The normal setup procedure will be performed for every test

    @classmethod
    def teardown_class(cls):
        pass  # the normal teardown procedure will be performed for every test

    def setup(self):
        # Run full reset between tests
        super(TestCovidThreshHighAbsolute, self).setup_class(nfc_tag='', nfc_fail_hard=False)
        super(TestCovidThreshHighAbsolute, self).setup()

    def teardown(self):
        """ Delete lot files from instrument.
        """
        super(TestCovidThreshHighAbsolute, self).teardown_class()

    def verify_thresh_block_high_absolute_result(
            self, lot_file_thresh_block_vals, high_optical_signals,
            thresh_val_results, range_assay_result, high_assay_result):

        high_sensitivity_true = False
        result = 0

        range_thresh = lot_file_thresh_block_vals[0]
        max_absolute_diff_high = lot_file_thresh_block_vals[2]
        switchover_high = lot_file_thresh_block_vals[3]
        range_sensitivity_avg = thresh_val_results[0]
        high_sensitivity_avg = thresh_val_results[1]

        range_assay_result = round(range_assay_result, 3)
        high_assay_result = round(high_assay_result, 3)

        self.logging.info('Range Assay Result from Test: {} and UUT: {}' \
                          .format(range_assay_result, range_sensitivity_avg))
        self.logging.info('High Assay Result from Test: {} and UUT: {}' \
                          .format(high_assay_result, high_sensitivity_avg))

        if (range_sensitivity_avg == range_assay_result) and (high_sensitivity_avg == high_assay_result):
            if range_assay_result < range_thresh:
                if high_assay_result < switchover_high:
                    for val in high_optical_signals:
                        diff_in_high = abs(val - high_sensitivity_avg)
                        if diff_in_high < max_absolute_diff_high:
                            high_sensitivity_true = True
                            result = high_sensitivity_avg
                            self.logging.info('High Sensitivity Average Used as Result: {}' \
                                              .format(high_sensitivity_avg))
                else:
                    self.logging.error('Was supposed to choose Absolute')
            else:
                self.logging.error('Was supposed to choose High Sensitivity Assay')

        return high_sensitivity_true, round(result, 3)

    def test_qual_thresh_block_high_absolute(self):
        """
        Check for qualitative threshold with absolute difference check and such that the threshold is set so that we should be
        selecting the high sensitivity result (rather than range). Confirm that those values are used.

        """
        assert self.overwrite_and_program_new_lot_file(
            lct_file_path=COVID_THRESH_BLOCK_HIGH_ABSOLUTE_FILE1), 'Error programming new tag.'

        self.log_start('Qualitative Threshold simulated system test - High Sensitivity Assay Absolute.')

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

        lot_file_thresh_block_high = self.get_thresh_block_high_values_from_lotfile()

        final_result = self.get_final_covid_result_from_TR()

        self.logging.info(final_result)

        result, final_result_chosen = self.verify_thresh_block_high_absolute_result(
            lot_file_thresh_block_high, high_calibrated_signals, thresh_values, range_assay_result, high_assay_result)

        assert result, 'ERROR: Did not choose High Sensitivity Assay Absolute.'

        assert self.verify_final_test_result(final_result_chosen, final_result), 'ERROR: Wrong final result chosen'

        self.log_complete()

    def test_qual_thresh_block_high_absolute_error(self):
        """
        Induce absolute max difference error and confirm that it occurred.
        """
        assert self.overwrite_and_program_new_lot_file(
            lct_file_path=COVID_THRESH_BLOCK_HIGH_ABSOLUTE_FILE1), 'Error programming new tag.'

        self.log_start('Qualitative Threshold simulated system test - High Sensitivity Assay Absolute - Error.')

        self.covid_sero_setup_no_patient_details(sample='Capillary', ohct_filter=WHOLE_BLOOD_FILTER)

        verdict = self.run_covid_sequence_with_varying_leds(LED_VARYING_INTENSITY, expected_msg=ERROR_THRESHOLD_MAX_DIFF_EXCEEDED)

        self.complete_to_end()

        assert verdict, 'ERROR: COVID failed to generate a result - Check if QOS is negative.'

        error_code = self.retrieve_thresholding_error_code_from_TR()

        assert (error_code == ERROR_CODE_MAX_DIFF_EXCEEDED), 'ERROR: Error code not generated - Test should have Error.'

        self.log_complete()
