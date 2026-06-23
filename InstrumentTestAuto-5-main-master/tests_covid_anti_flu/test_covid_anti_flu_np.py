"""

Test for COVID Ag & Flu A/B assay - Using Nasopharyngeal sample type for 42 degrees.
S-RD-DOUT-00335 SARS-CoV-2 Ag & Flu A/B Assay Processing Specification

"""
from framework.assay_general.constants import NO_ERROR_CODE
from framework.immuno.base_test_covid_antigen_flu import BaseTestCovidAntiFlu
from framework.immuno.immuno_constants import NASOPHARYNGEAL_SWAB

COVID_ANTI_FLU_JAPAN_42 = 'covid_flu_binaries/covid_flu_42_binaries/Master_Covid_Anti_Flu_42_1000243_JAPAN.lct'


class TestCovidAntiFluNasopharyngeal(BaseTestCovidAntiFlu):

    def test_Covid_Anti_Flu_nasopharyngeal(self):
        """
                Simulated system test for the COVID Ag & Flu A/B assay using nasopharyngeal using a JAPAN lot file.

                This test follows the complete sequence of steps required to process a nasal sample and display a result.
                It assumes an instrumented device and test strip are available,
                along with a user interface driven via the console.

                Steps:
                    1. The unit under test is prepared to run COVID Ag & Flu A/B assay.
                    2. A nasal sample is applied.
                    3. The device door is closed.
                    4. Fluid detection triggers are simulated.
                    5. A suitable illumination profile is applied.
                    6. The Covid Antigen result is displayed on the screen.

                Note:
                    This test does not validate the accuracy of the result itself, only that a result is displayed.
                """

        assert self.overwrite_and_program_new_lot_file(lct_file_path=
                                                       COVID_ANTI_FLU_JAPAN_42), 'Error programming new tag.'

        self.logging.info(
            '*** Test Start: Covid antigen simulated system test - Nasopharyngeal sample type with JAPAN lot file.')

        self.covid_antigen_flu_setup_no_patient_details(sample='Nasopharyngeal')

        verdict = self.run_covid_antigen_flu_sequence()

        self.complete_to_end()

        assert verdict, 'Covid Flu failed to generate result - Check if QOS is negative.'

        result = self._verify_sample_type_and_error_code(error_code_expected=NO_ERROR_CODE,
                                                         sample_type_expected=NASOPHARYNGEAL_SWAB)

        assert result, 'ERROR: Failed to verify Sample type and Error Code.'

        displayed_assays = self.get_displayed_results_from_tr()

        expected_displayed_result_assays = self.get_list_of_expected_displayed_result_assays()

        self.logging.info('Displayed assays from TR: {}'.format(displayed_assays))

        self.logging.info('Expected Displayed assays: {}'.format(expected_displayed_result_assays))

        assert (displayed_assays == expected_displayed_result_assays), 'ERROR: Wrong assays displayed.'

        self.logging.info(
            '*** Test Complete: Covid Antigen/Flu simulated system test - Nasopharyngeal sample type with JAPAN lot file.')
