"""
Test for Covid Antigen Ultra Pooled assay - Using a Nasal sample type.

This test verifies that the final SARS-CoV-2 Ag Ultra Pooled result is within Zone 1 (NEGATIVE),
meaning the test result is negative, and the values fall below the defined low limit for detection.

"""

from __future__ import absolute_import
from framework.immuno.base_test_covid_antigen_ultra_pooled import BaseTestCovidAntiUltraPooled
from framework.immuno.immuno_constants import SARS_CoV2_AG, COVID_NEGATIVE

COVID_ULTRA_POOLED_ZONE1_NEGATIVE_RESULT_FILE1 = ("covid_ultra_pooled_binaries/"
                                                  "Master_Covid_Ultra_Pooled_1000243_zone1.lct")


class TestCovidAntiUltraPooledNegativeFinalResult(BaseTestCovidAntiUltraPooled):

    def test_covid_anti_ultra_pooled_negative_final_result(self):
        """
        Covid Antigen Ultra Pooled simulated system test for verifying a negative final result.

        This test steps through the Covid Antigen Ultra Pooled process, from applying a nasal sample to
        getting a result on screen.
        In this case, we expect the result to be NEGATIVE (Zone 1 value).

        Test Steps:
            - Prepare the UUT (Unit Under Test) to measure Covid Antigen Ultra Pooled using a nasal sample.
            - Program the lot file with the negative result configuration (Zone 1).
            - Apply the sample, close the door, and simulate fluid detection.
            - Proceed with the assay until a final result is displayed.
            - Verify that the final result for SARS-CoV-2 Ag is NEGATIVE.
        """

        self.logging.info(
            '*** Test Start: Covid antigen ultra pooled simulated system test - Verifying Negative (-) final result.')

        assert self.overwrite_and_program_new_lot_file(lct_file_path=COVID_ULTRA_POOLED_ZONE1_NEGATIVE_RESULT_FILE1), (
            'FAIL: Error programming new tag.')

        self.covid_antigen_ultra_pooled_setup_with_patient_details()

        verdict = self.run_covid_antigen_ultra_pooled_sequence()

        self.complete_to_end()

        assert verdict, 'FAIL: Covid Antigen Ultra Pooled failed to generate result - Check if QOS is negative.'

        (assay_name_0, result_0) = self.get_qualitative_results_from_tr(block_number=0)

        ERROR_MESSAGE_ASSAY_NAME = 'FAIL: Actual Assay name is {} and Expected Assay name is {}'
        ERROR_MESSAGE_ASSAY_RESULT = 'FAIL: Actual result is {} and expected result is NEGATIVE -'

        assert (assay_name_0 == SARS_CoV2_AG), ERROR_MESSAGE_ASSAY_NAME.format(assay_name_0, 'SARS-Cov-2 Ag')

        assert (result_0 == COVID_NEGATIVE), ERROR_MESSAGE_ASSAY_RESULT.format(result_0)

        self.logging.info(
            '*** Test Complete: Covid antigen ultra pooled simulated system test '
            '- Verifying Negative (-) final result.')
