"""

Test for COVID Ag & Flu A/B assay - Using Nasal Swab sample type for 42 degrees.
S-RD-DOUT-00355 - SARS-CoV-2 Ag & Flu A/B Assay Processing Specification

"""
from framework.assay_general.constants import NO_ERROR_CODE
from framework.immuno.base_test_covid_antigen_flu import BaseTestCovidAntiFlu
from framework.immuno.immuno_constants import NASAL_SWAB

COVID_ANTI_FLU_JAPAN_42 = 'covid_flu_binaries/covid_flu_42_binaries/Master_Covid_Anti_Flu_42_1000243_JAPAN.lct'


class TestCovidAntiFluNasal(BaseTestCovidAntiFlu):

    def setup(self):
        super(TestCovidAntiFluNasal, self).setup()


    def verify_covid_anti_flu_nasal(self):
        """
              Executes the COVID Ag & Flu A/B assays test using a nasal swab sample for 42 degrees and validates the process.

              The method initiates the test sequence, checks for a successful completion, verifies the test purpose (
              patient test), and ensures the correct sample type and error code (no error code) are recorded.
              Additionally,
              it compares the displayed results with the expected assays
              to confirm that the test followed the correct workflow and returned accurate results.
              """
        self.covid_antigen_flu_setup_no_patient_details(sample='Nasal')

        verdict = self.run_covid_antigen_flu_sequence()

        self.complete_to_end()

        assert verdict, 'COVID Ag/Flu failed to generate result - Check if QOS is negative.'

        result = self._verify_sample_type_and_error_code(error_code_expected=NO_ERROR_CODE,
                                                         sample_type_expected=NASAL_SWAB)

        assert result, 'ERROR: Failed to verify Sample type and Error Code.'

        displayed_assays = self.get_displayed_results_from_tr()

        expected_displayed_result_assays = self.get_list_of_expected_displayed_result_assays()

        self.logging.info('Displayed assays from TR: {}'.format(displayed_assays))

        self.logging.info('Expected Displayed assays: {}'.format(expected_displayed_result_assays))

        assert (displayed_assays == expected_displayed_result_assays), 'ERROR: Wrong assays displayed.'

    def test_covid_anti_flu_nasal(self):
        """
            Simulated system test for the COVID Ag & Flu A/B assay using a nasal swab for 42 degrees using a CE-compliant lot file.

            This test follows the complete sequence of steps required to process a nasal sample and display a result.
            It assumes an instrumented device and test strip are available,
            along with a user interface driven via the console.

            Steps:
                1. The unit under test is prepared to run COVID Ag & Flu A/B assay.
                2. A nasal sample is applied.
                3. The device door is closed.
                4. Fluid detection triggers are simulated.
                5. A suitable illumination profile is applied.
                6. The COVID Ag & Flu A/B assay result is displayed on the screen.

            Note:
                This test does not validate the accuracy of the result itself, only that a result is displayed.
            """

        self.logging.info('*** Test Start: Covid Antigen/Flu simulated system test - Nasal.')

        self.verify_covid_anti_flu_nasal()

        self.logging.info(
            '*** Test Complete: Covid Antigen/Flu simulated system test - Nasal with CE lot file.')

    def test_covid_anti_flu_nasal_JAPAN(self):
        """
        Simulated system test for the COVID Ag & Flu A/B assay using a nasal swab for 42 degrees using a JAPAN-specific lot file.

        This test follows the complete sequence of steps required to process a nasal sample and display a result.
        It assumes an instrumented device and test strip are available,
        along with a user interface driven via the console.

        Steps:
            1. The unit under test is prepared to runCOVID Ag & Flu A/B assay.
            2. A nasal sample is applied.
            3. The device door is closed.
            4. Fluid detection triggers are simulated.
            5. A suitable illumination profile is applied.
            6. The COVID Ag & Flu A/B assay result is displayed on the screen.

        Note:
            This test does not validate the accuracy of the result itself, only that a result is displayed.
        """

        assert self.overwrite_and_program_new_lot_file(lct_file_path=
                                                       COVID_ANTI_FLU_JAPAN_42), 'Error programming new tag.'

        self.logging.info('*** Test Start: Covid Antigen/Flu simulated system test - Nasal with JAPAN lot file.')

        self.verify_covid_anti_flu_nasal()

        self.logging.info(
            '*** Test Complete: Covid Antigen/Flu simulated system test - Nasal with JAPAN lot file.')
