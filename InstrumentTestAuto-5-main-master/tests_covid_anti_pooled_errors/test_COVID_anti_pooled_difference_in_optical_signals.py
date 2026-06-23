"""
This test script is focused on verifying the Covid pooled antigen assay's ability to handle maximum difference
thresholds for high and range assays.
The tests aim to ensure that appropriate error codes are generated when the
results exceed defined limits, indicating a problem with the assay measurements.
"""

from __future__ import absolute_import
from framework.assay_general.constants import (ERROR_CODE_QUANT_HIGH_MAX_DIFF_EXCEEDED, NO_ERROR_CODE,
                                               ERROR_CODE_QUANT_RANGE_MAX_DIFF_EXCEEDED)
from framework.immuno.base_test_covid_antigen_pooled import BaseTestCovidAntiPooled
from framework.immuno.immuno_constants import DIFFERENCE_CHECK

COVID_ANTI_POOLED_DIFF_HIGH = "covid_binaries/covid_anti_pooled/Master_Covid_Anti_Pooled_1000243_difference_check_high_assay.lct"
COVID_ANTI_POOLED_DIFF_RANGE = "covid_binaries/covid_anti_pooled/Master_Covid_Anti_Pooled_1000243_difference_check_range.lct"


class TestCovidAntiPooledDifferenceInSignals(BaseTestCovidAntiPooled):

    def setup(self):
        """
        Prepares the test environment before each test is run, ensuring all configurations are properly
        initialised.
        """
        self.setup_class()
        super(TestCovidAntiPooledDifferenceInSignals, self).setup()

    def teardown(self):
        """
        Cleans up the test environment after each test by deleting the lot files from the instrument.
        """
        self.teardown_class()

    def _run_COVID_anti_pooled_sequence_get_error_code_from_result_block(self, block_number):
        """
        Runs the Covid antigen sequence and retrieves the error code.
        """
        self.covid_pooled_antigen_setup_no_patient_details(num_of_patients_to_add=2, sample='Nasal')

        verdict = self.run_covid_antigen_sequence()

        self.clear_error_and_complete_to_end()

        error_code = self.get_thresholding_error_code_from_TR(block_number=block_number)

        return verdict, error_code

    def _verify_difference_check_error(self, expected_error_code):
        """
        Verifies that an error code is generated when there is a difference check error.
        """
        verdict, error_code = self._run_COVID_anti_pooled_sequence_get_error_code_from_result_block(block_number=5)

        assert not verdict, 'COVID Antigen assay failed to generate result - Check if QOS is negative.'

        assert (error_code == expected_error_code), ('ERROR: Error code not generated - Test should have generated an '
                                                     'Error.')

    def test_COVID_anti_pooled_difference_check(self):
        """
        Tests the basic difference check for the Covid pooled antigen assay.
        """
        self.logging.info(
            '*** Test Start: Covid antigen pooled simulated system test - Verifying Difference Check.')

        self.covid_pooled_antigen_setup_no_patient_details(num_of_patients_to_add=2, sample='Nasal')

        verdict = self.run_covid_antigen_sequence()

        self.complete_to_end()

        assert verdict, 'COVID failed to generate result - Check if QOS is negative.'

        assay_name_result_idx_6 = self.get_assay_name_from_TR(block_number=5)

        assert (assay_name_result_idx_6 == "Difference Check"), ('ERROR: For result index 6 expected assay name is: {'
                                                                 '}, but actual assay name displayed is:{}').format(
            DIFFERENCE_CHECK, assay_name_result_idx_6)

        error_code = self.get_thresholding_error_code_from_TR(block_number=5)

        assert (error_code == NO_ERROR_CODE), 'ERROR: Error code generated - Test should have no Error.'

        self.logging.info(
            '*** Test Complete: Covid antigen pooled simulated system test - Verifying Difference Check.')

    def test_COVID_anti_pooled_difference_check_high_error(self):
        """
        This test steps through the SARS-CoV-2 Ag process for to the point the software reports an error
        code 2602 when the difference of Chosen High Assays
        (High Sensitivity Assay Bitfield) in the quantitative
        result parameters thresholding is <= Maximum Difference High Assay in the lot file for result index 6.
        """

        assert self.overwrite_and_program_new_lot_file(
            lct_file_path=COVID_ANTI_POOLED_DIFF_HIGH), 'Error programming new tag.'

        self.logging.info(
            '*** Test Start: SARS-CoV-2 Ag pool simulated system test - Verifying Difference Check: High assay'
            ' Result index 6.')

        self._verify_difference_check_error(ERROR_CODE_QUANT_HIGH_MAX_DIFF_EXCEEDED)

        self.logging.info(
            '*** Test Complete: SARS-CoV-2 Ag pool simulated system test - Verifying Difference Check: High assay'
            ' Result index 6.')

    def test_COVID_anti_pooled_difference_check_range_error(self):
        """
        This test steps through the SARS-CoV-2 Ag process to the point the software reports an
        error code 2603 when the difference of Chosen High Assays (High Sensitivity Assay Bitfield) in the
        quantitative result parameters thresholding is > Maximum Difference High Assay and the difference of Chosen
        Range Assays (Range Assay Bitfield) is <= Maximum Difference Range value in the lot file for result index 6.
        """
        assert self.overwrite_and_program_new_lot_file(
            lct_file_path=COVID_ANTI_POOLED_DIFF_RANGE), 'Error programming new tag.'

        self.logging.info(
            '*** Test Start: SARS-CoV-2 Ag pool simulated system test - Verifying Difference Check: Range assay'
            ' Result index 6.')

        self._verify_difference_check_error(ERROR_CODE_QUANT_RANGE_MAX_DIFF_EXCEEDED)

        self.logging.info(
            '*** Test Complete: SARS-CoV-2 Ag pool simulated system test - Verifying Difference Check: Range assay'
            ' Result index 6.')
