"""
Test for Covid Antigen Ultra assay - Using a Nasal sample type.

This test verifies that the final SARS-CoV-2 Ag Ultra result falls within Zone 2 (POSITIVE),
which indicates that the result is positive and falls between the low and high limits for detection.

"""

from __future__ import absolute_import
from framework.immuno.base_test_covid_antigen_ultra import BaseTestCovidAntiUltra
from framework.immuno.immuno_constants import COVID_POSITIVE, SARS_CoV2_AG


class TestCovidAntiUltraPositiveFinalResult(BaseTestCovidAntiUltra):

    def test_covid_anti_ultra_positive_final_result(self):
        """
         Covid Antigen Ultra simulated system test for verifying a negative final result.

        This test steps through the Covid Antigen Ultra process, from applying a nasal sample to
        getting a result on screen.
        In this case, we expect the result to be POSITIVE (Zone 2 value).

        Test Steps:
            - Prepare the UUT (Unit Under Test) to measure Covid Antigen Ultra using a nasal sample.
            - Program the lot file with the positive result configuration (Zone 2).
            - Apply the sample, close the door, and simulate fluid detection.
            - Proceed with the assay until a final result is displayed.
            - Verify that the final result for SARS-CoV-2 Ag is POSITIVE.

        """

        self.logging.info(
            '*** Test Start: Covid antigen ultra simulated system test - Verifying Positive (+) final result.')

        self.covid_antigen_ultra_setup_no_patient_details(sample='Nasal')

        verdict = self.run_covid_antigen_ultra_sequence()

        self.complete_to_end()

        assert verdict, 'FAIL: COVID failed to generate result - Check if QOS is negative.'

        (assay_name_0, result_0) = self.get_qualitative_results_from_tr(block_number=0)

        ERROR_MESSAGE_ASSAY_NAME = 'FAIL: Actual Assay name is {} and Expected Assay name is {}'
        ERROR_MESSAGE_ASSAY_RESULT = 'FAIL: Actual result is {} and expected result is POSITIVE +'

        assert (assay_name_0 == SARS_CoV2_AG), ERROR_MESSAGE_ASSAY_NAME.format(assay_name_0, 'SARS-Cov-2 Ag')

        assert (result_0 == COVID_POSITIVE), ERROR_MESSAGE_ASSAY_RESULT.format(result_0)

        self.logging.info(
            '*** Test Complete: Covid antigen ultra simulated system test - Verifying Positive (+) final result.')
