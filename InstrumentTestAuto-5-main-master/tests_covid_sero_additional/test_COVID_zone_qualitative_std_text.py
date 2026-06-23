'''
Test for COVID assay - Using Capillary sample type.

Here we assess that the final SARS-CoV-2 S1-S1, SARS-CoV-2 Ab and AOS results are in:
Assay 2/Result 2 - Zone 1 - LowQualTextabcdefghi
Assay 6/Result 6 - Zone 3 - MidQualTextabcdefghi
Assay 7/Result 7 - Zone 2 - HighQualTextabcdefgh

This test verifies that for each qualitative result, the Lot Calibration File shall
specify the text to be displayed for each zone that the result might fall within.
The text for each zone shall comprise of a string of up to 20 characters.

Lot file modified in Lot Specific Information > Qualitative Assay Threshold Parameters
Assay Index 2:
High Limit: 10000000
Low Limit: 990000

Assay Index 6:
High Limit: 10000000
Low Limit: 1

Assay Index 7:
High Limit: 2
Low Limit: 1

Note: assay 5 is Control.

Ref: S-RD-DOUT-00230 SARS-CoV-2 Ab Assay Proc Spec

'''

from __future__ import absolute_import
from framework.assay_general.constants import WHOLE_BLOOD_FILTER
from framework.immuno.base_test_covid_sero import BaseTestCovidSero
from framework.immuno.immuno_constants import (SARS_CoV2_S1_S1,
                                               SARS_CoV2_Ab, AOS)

COVID_SERO_ZONE_TEXTS_MOD_FILE1 = 'covid_binaries/covid_sero/Master_Covid_Sero_1000243_qual_zone_text_mod.lct'

EXPECTED_LOW_LIMIT_TEXT = 'LowQualTextabcdefghi'
EXPECTED_MID_LIMIT_TEXT = 'MidQualTextabcdefghi'
EXPECTED_HIGH_LIMIT_TEXT = 'HighQualTextabcdefgh'


class TestQualitativeStdZoneTexts(BaseTestCovidSero):


    def test_Covid_Sero_capillary_qualitative_std_txt_zones(self):
        '''Covid serology simulated system test.

        This test steps through the serology process to the point of
        getting a result on screen.

        The Test requires an instrumented device and strip.

        The strip detect sample detect and fluid detect points are controlled
        via the Pi breakout, the Strip used has a scanned image of the strip
        for edge detect and a barcode for the read.

        The UI is driven via the console touch command.

        This test could be read as::

            Given the UUT is ready to measure serology
            When a sample is applied
            When the door is closed 
            When the fluid detects are triggered 
            When a suitable illumination profile is given
            Then an appropriate COVID results are displayed 
            In this case assay 2 should fall in Zone 1 with
            Zone 1 Text, assay 6 should fall in Zone 2 with
            Zone 2 Text and assay 7 should fall in Zone 3 with
            Zone 3 Text.

        .. note:: This test does not validate the actual result it merely
                  registers that a result was returned.


        '''
        # Copy the appropriate Lot file from those available.
        assert self.overwrite_and_program_new_lot_file(lct_file_path=COVID_SERO_ZONE_TEXTS_MOD_FILE1), ('Error '
                                                                                                        'programming '
                                                                                                        'new tag.')
        self.logging.info(
            '*** Test Start: Covid serology simulated system test - Verifying Qualitative Std Text.')

        self.covid_sero_setup_no_patient_details(sample='Capillary', ohct_filter=WHOLE_BLOOD_FILTER)

        verdict = self.run_covid_sequence()

        self.complete_to_end()

        assert verdict, 'COVID failed to generate result - Check if QOS is negative.'

        assay_name_2, assay_name_6, assay_name_7, result_2, result_6, result_7 = self.get_covid_sero_qualitative_result_from_TR()

        ERROR_MESSAGE = 'ERROR: {0}  expected result is {1}, actual is {2}.'

        assert (assay_name_2 == SARS_CoV2_S1_S1 and result_2 == EXPECTED_LOW_LIMIT_TEXT), ERROR_MESSAGE.format(
            assay_name_2, EXPECTED_LOW_LIMIT_TEXT, result_2)

        assert (assay_name_6 == SARS_CoV2_Ab and result_6 == EXPECTED_MID_LIMIT_TEXT), ERROR_MESSAGE.format(
            assay_name_6, EXPECTED_MID_LIMIT_TEXT, result_6)

        assert (assay_name_7 == AOS and result_7 == EXPECTED_HIGH_LIMIT_TEXT), ERROR_MESSAGE.format(
            assay_name_7, EXPECTED_HIGH_LIMIT_TEXT, result_7)

        self.logging.info(
            '*** Test Complete: Covid serology simulated system test - Verifying Qualitative Std Text.')

