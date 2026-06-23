"""
Test for Covid Pooled Antigen assay - Using a Nasopharyngeal sample type.
Reference: S-RD-DOUT-00229: SARS-CoV-2 Antigen Assay Processing Specification
"""
from __future__ import absolute_import
from framework.assay_general.constants import NO_ERROR_CODE, POOLED_TEST
from framework.immuno.base_test_covid_antigen_pooled import BaseTestCovidAntiPooled
from framework.immuno.immuno_constants import NASOPHARYNGEAL_SWAB


class TestCovidAntiPooledNasopharyngeal(BaseTestCovidAntiPooled):

    def test_Covid_Anti_pooled_nasopharyngeal(self):
        """
        Executes the Covid pooled antigen test using a nasopharyngeal sample and validates the entire process.

        The method initiates the antigen test sequence with pooled samples (5 patients), validates the
        successful completion of the test, and verifies key metrics such as test purpose, sample type,
        and error codes.

        Key Steps:
        - Start the pooled antigen test with 5 nasal swab samples.
        - Validate that the test completes successfully and generates accurate results.
        - Ensure the test is recorded as a pooled test (POOLED_TEST).
        - Verify that the sample type is nasal swab (NASOPHARYNGEAL_SWAB) and no errors (NO_ERROR_CODE) are reported.
        - Confirm that the displayed assay results match the expected results from the test specification.

        Raises:
            AssertionError: If any of the verification steps fail,
            or if the test does not complete successfully.
        """

        self.logging.info(
            '*** Test Start: Covid antigen pooled simulated system test - Nasopharyngeal sample type with CE lot file.')

        self.covid_pooled_antigen_setup_with_patient_details(num_of_patients_to_add=5, sample='Nasopharyngeal')

        verdict = self.run_covid_antigen_sequence()

        self.complete_to_end()

        assert verdict, 'COVID failed to generate result - Check if QOS is negative.'

        test_purpose_result_summary = self._verify_test_purpose_from_tr(expected_test_purpose=POOLED_TEST)

        assert test_purpose_result_summary, "ERROR: incorrect test purpose recorded in test result"

        result = self._verify_sample_type_and_error_code(error_code_expected=NO_ERROR_CODE,
                                                         sample_type_expected=NASOPHARYNGEAL_SWAB)

        assert result, 'ERROR: Failed to verify Sample type and Error Code.'

        displayed_assays = self.get_displayed_results_from_tr()
        expected_displayed_result_assays = self.get_list_of_expected_displayed_result_assays()

        self.logging.info('Displayed assays from TR: {}'.format(displayed_assays))
        self.logging.info('Expected Displayed assays: {}'.format(expected_displayed_result_assays))

        assert (displayed_assays == expected_displayed_result_assays), 'ERROR: Wrong assays displayed.'

        self.logging.info(
            '*** Test Complete: Covid antigen pooled simulated system test - Nasopharyngeal sample type with CE lot '
            'file.')
