"""
Test for Covid Antigen Ultra assay - Using a Nasal Swab sample type.

This test verifies that the final results fall into specific zones with corresponding
qualitative text displayed for each zone:

- Assay 1/Result 1 - Zone 1: LowQualTextabcdefghi
- Assay 3/Result 3 - Zone 2: MidQualTextabcdefghi
- Assay 4/Result 4 - Zone 3: HighQualTextabcdefgh

The lot of calibration file specifies the text for each zone, which should be displayed
based on the result limits defined for each assay index.

The text for each zone shall comprise a string of up to 20 characters.

"""

from __future__ import absolute_import
from framework.immuno.base_test_covid_antigen_ultra import BaseTestCovidAntiUltra
from framework.immuno.immuno_constants import SARS_CoV2_AG

COVID_ULTRA_ZONE_TEXTS_MOD_FILE1 = 'covid_ultra_binaries/Master_Covid_Ultra_1000243_zone_text_limit.lct'

EXPECTED_LOW_LIMIT_TEXT = 'LowQualTextabcdefghi'
EXPECTED_MID_LIMIT_TEXT = 'MidQualTextabcdefghi'
EXPECTED_HIGH_LIMIT_TEXT = 'HighQualTextabcdefgh'


class TestCovidUltraQualitativeStdZoneTexts(BaseTestCovidAntiUltra):

    def test_Covid_Ultra_capillary_qualitative_std_txt_zones(self):
        """
        Covid Ultra simulated system test for verifying qualitative text for different result zones.

        This test steps through the Covid Ultra process to verify that qualitative text is displayed
        based on the lot calibration file's defined zones.

        Test Steps:
            - Prepare the UUT (Unit Under Test) for a nasal sample measurement.
            - Apply the sample, simulate fluid detection, and run the assay.
            - Verify that each qualitative result is displayed correctly:
                - Assay 1/Result 1 (Zone 1) should display 'LowQualTextabcdefghi'.
                - Assay 3/Result 3 (Zone 2) should display 'MidQualTextabcdefghi'.
                - Assay 4/Result 4 (Zone 3) should display 'HighQualTextabcdefgh'.

        """
        # Copy the appropriate Lot file from those available.
        assert self.overwrite_and_program_new_lot_file(lct_file_path=COVID_ULTRA_ZONE_TEXTS_MOD_FILE1), ('Error '
                                                                                                         'programming '
                                                                                                         'new tag.')

        self.logging.info(
            '*** Test Start: Covid Antigen Ultra simulated system test - Verifying Qualitative Std Text.')

        self.covid_antigen_ultra_setup_no_patient_details(sample='Nasal')

        verdict = self.run_covid_antigen_ultra_sequence()

        self.complete_to_end()

        assert verdict, 'FAIL: Covid Antigen Ultra failed to generate result - Check if QOS is negative.'

        (assay_name_1, result_1) = self.get_qualitative_results_from_tr(block_number=0)
        (assay_name_3, result_3) = self.get_qualitative_results_from_tr(block_number=2)
        (assay_name_4, result_4) = self.get_qualitative_results_from_tr(block_number=3)

        ERROR_MESSAGE = 'ERROR: {0}  expected result is {1}, actual is {2}.'

        assert (assay_name_1 == SARS_CoV2_AG and result_1 == EXPECTED_LOW_LIMIT_TEXT), ERROR_MESSAGE.format(
            assay_name_1, EXPECTED_LOW_LIMIT_TEXT, result_1)

        assert (assay_name_3 == SARS_CoV2_AG and result_3 == EXPECTED_MID_LIMIT_TEXT), ERROR_MESSAGE.format(
            assay_name_3, EXPECTED_MID_LIMIT_TEXT, result_3)

        assert (assay_name_4 == SARS_CoV2_AG and result_4 == EXPECTED_HIGH_LIMIT_TEXT), ERROR_MESSAGE.format(
            assay_name_4, EXPECTED_HIGH_LIMIT_TEXT, result_4)

        self.logging.info(
            '*** Test Complete: Covid Antigen Ultra simulated system test - Verifying Qualitative Std Text.')
