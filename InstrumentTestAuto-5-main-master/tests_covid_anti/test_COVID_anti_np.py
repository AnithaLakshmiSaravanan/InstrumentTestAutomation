"""
Test for Covid Antigen assay - Using a Nasopharyngeal sample type.
S-RD-DOUT-00229: SARS-CoV-2 Antigen Assay Processing Specification
"""
from __future__ import absolute_import
from framework.assay_general.constants import NO_ERROR_CODE, PATIENT_TEST
from framework.immuno.base_test_covid_antigen import BaseTestCovidAnti
from framework.immuno.immuno_constants import NASOPHARYNGEAL_SWAB


class TestCovidAntiNasopharyngeal(BaseTestCovidAnti):

    def test_Covid_Anti_nasopharyngeal(self):
        """
        Simulated system test for the COVID Antigen assay using nasopharyngeal using a CE-compliant lot file.

        This test follows the complete sequence of steps required to process a nasal sample and display a result.
        It assumes an instrumented device and test strip are available,
        along with a user interface driven via the console.

        Steps:
            1. The unit under test is prepared to run Covid Antigen  assay.
            2. A nasal sample is applied.
            3. The device door is closed.
            4. Fluid detection triggers are simulated.
            5. A suitable illumination profile is applied.
            6. The Covid Antigen result is displayed on the screen.

        Note:
            This test does not validate the accuracy of the result itself, only that a result is displayed.
        """

        self.logging.info(
            '*** Test Start: Covid antigen simulated system test - Nasopharyngeal sample type with CE lot file.')

        self.covid_antigen_setup_no_patient_details(sample='Nasopharyngeal')

        verdict = self.run_covid_antigen_sequence()

        self.complete_to_end()

        assert verdict, 'COVID failed to generate result - Check if QOS is negative.'

        test_purpose_result_summary = self._verify_test_purpose_from_tr(expected_test_purpose=PATIENT_TEST)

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
            '*** Test Complete: Covid antigen simulated system test - Nasopharyngeal sample type with CE lot file.')
