"""
COVID Antigen & RSV Assay Test - Nasal Swab Sample

This script defines a test for the COVID Antigen and RSV assay using a nasal swab sample.
The test verifies that the system processes the sample correctly, displays the appropriate results,
and checks for expected sample type, error code, and test purpose.

Reference: S-RD-DOUT-00552 - SARS-CoV-2 & RSV Assay Processing Specification.
"""
from __future__ import absolute_import
from framework.assay_general.constants import NO_ERROR_CODE, PATIENT_TEST
from framework.immuno.base_test_covid_antigen_rsv import BaseTestCovidAntiRSV
from framework.immuno.immuno_constants import NASAL_SWAB


class TestCovidAntiRSVNasal(BaseTestCovidAntiRSV):

    def verify_covid_anti_rsv_nasal(self):

        """
        Verify the process for the COVID Antigen & RSV assay with a nasal swab.

        This method handles the core test flow:
            1. Setup the test with a nasal swab sample.
            2. Run the COVID Antigen & RSV sequence.
            3. Verify the test purpose is recorded correctly (PATIENT_TEST).
            4. Verify the sample type and error code.
            5. Check that the displayed assays match the expected results.

        Raises:
            AssertionError: If the sequence fails to generate a result, or if the
                            test purpose, sample type, error code, or displayed assays are incorrect.
        """

        self.covid_antigen_rsv_setup_no_patient_details(sample='Nasal')

        verdict = self.run_covid_antigen_rsv_sequence()

        self.complete_to_end()

        assert verdict, 'COVID Ag & RSV failed to generate result - Check if QOS is negative.'

        test_purpose_result_summary = self._verify_test_purpose_from_tr(expected_test_purpose=PATIENT_TEST)

        assert test_purpose_result_summary, "ERROR: incorrect test purpose recorded in test result"

        result = self._verify_sample_type_and_error_code(error_code_expected=NO_ERROR_CODE,
                                                         sample_type_expected=NASAL_SWAB)

        assert result, 'ERROR: Failed to verify Sample type and Error Code.'

        displayed_assays = self.get_displayed_results_from_tr()

        expected_displayed_result_assays = self.get_list_of_expected_displayed_result_assays()

        self.logging.info('Displayed assays from TR: {}'.format(displayed_assays))

        self.logging.info('Expected Displayed assays: {}'.format(expected_displayed_result_assays))

        assert (displayed_assays == expected_displayed_result_assays), 'ERROR: Wrong assays displayed.'

    def test_covid_anti_rsv_nasal(self):
        """
               Full system test for COVID Antigen & RSV assay with a nasal swab sample.

               This test ensures the assay process is correctly executed and validated.

               Test Flow:
                   1. Run the core verification flow (`verify_covid_anti_rsv_nasal`).

        Assertions:
            - The test generates a result.
            - The test purpose matches PATIENT_TEST.
            - The sample type and error code match expected values.
            - Displayed assays align with expected results.

        Raises:
            AssertionError: If the process or verification steps fail.
        """

        self.logging.info('*** Test Start: Covid Antigen & RSV simulated system test - Nasal with CE lot file.')

        self.verify_covid_anti_rsv_nasal()

        self.logging.info(
            '*** Test Complete: Covid Antigen & RSV simulated system test - Nasal with CE lot file.')
