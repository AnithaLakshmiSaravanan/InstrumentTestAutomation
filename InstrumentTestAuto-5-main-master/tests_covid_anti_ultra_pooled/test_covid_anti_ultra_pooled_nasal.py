"""

Test for COVID Ag Ultra Pooled assay - Using a Nasal Swab sample type.
S-RD-DOUT-00690 - SARS-CoV-2 Ag Ultra Assay Processing Specification

"""
from __future__ import absolute_import
from framework.assay_general.constants import NO_ERROR_CODE, POOLED_TEST
from framework.immuno.base_test_covid_antigen_ultra_pooled import BaseTestCovidAntiUltraPooled
from framework.immuno.immuno_constants import NASAL_SWAB


class TestCovidAntiUltraPooled(BaseTestCovidAntiUltraPooled):

    def verify_covid_anti_ultra_pooled_nasal(self):
        """
        Verifies the Covid Antigen Pooled Ultra assay using a nasal swab sample.

            The method steps through the entire testing sequence:
                1. Set up the assay with two patient details.
                2. Runs the antigen test process.
                3. Completes the process and verifies the result.
                4. The test purpose is correctly identified as Patient test.
                5. Asserts that the sample type (Nasal Swab) and error code (No error code) are as expected.
                6. Confirms that the displayed assay results match the expected outcomes.

                Raises:
                    AssertionError:
                    If the assay process fails at any stage or incorrect results are displayed.
        """
        self.covid_antigen_ultra_pooled_setup_with_patient_details(sample='Nasal')

        verdict = self.run_covid_antigen_ultra_pooled_sequence()

        self.complete_to_end()

        assert verdict, 'FAIL: Covid antigen Ultra pooled failed to generate result - Check if QOS is negative.'

        test_purpose_result_summary = self._verify_test_purpose_from_tr(expected_test_purpose=POOLED_TEST)

        assert test_purpose_result_summary, "ERROR: incorrect test purpose recorded in test result"

        result = self._verify_sample_type_and_error_code(error_code_expected=NO_ERROR_CODE,
                                                         sample_type_expected=NASAL_SWAB)

        assert result, 'ERROR: Failed to verify Sample type and Error Code.'

        displayed_assays = self.get_displayed_results_from_tr()

        expected_displayed_result_assays = self.get_list_of_expected_displayed_result_assays()

        self.logging.info('Displayed assays from TR: {}'.format(displayed_assays))

        self.logging.info('Expected Displayed assays: {}'.format(expected_displayed_result_assays))

        assert (displayed_assays == expected_displayed_result_assays), 'FAIL: Wrong assays displayed.'

    def test_covid_anti_ultra_pooled_nasal(self):
        """
        Simulated system test for the Covid Antigen Ultra Pooled assay using a nasal swab.

        This test follows the complete sequence of steps required to process a nasal sample and display a result.
        It assumes an instrumented device and test strip are available,
        along with a user interface driven via the console.

        Steps:
            1. The unit under test is prepared to run Covid Antigen Ultra Pooled assay.
            2. A nasal sample is applied.
            3. The device door is closed.
            4. Fluid detection triggers are simulated.
            5. A suitable illumination profile is applied.
            6. The Covid Antigen Ultra Pooled result displayed on the screen.

        Note:
            This test does not validate the accuracy of the result itself, only that a result is displayed.
        """

        self.logging.info('*** Test Start: Covid Antigen Ultra pooled simulated system test - Nasal.')

        self.verify_covid_anti_ultra_pooled_nasal()

        self.logging.info(
            '*** Test Complete: Covid Antigen Ultra pooled simulated system test - Nasal.')
