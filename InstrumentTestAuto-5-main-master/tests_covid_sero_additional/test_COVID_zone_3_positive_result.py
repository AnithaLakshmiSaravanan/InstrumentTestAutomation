'''
Test for COVID assay - Using Capillary sample type.

Here we assess that the final SARS-CoV-2 S1-S1, SARS-CoV-2 Ab and AOS results are in Zone 3 - Positive.

This test verifies a result that is above the high limit
specified in the lot calibration file under:
Qualitative Assay Threshold Parameters block.

Lot file modified in Lot Specific Information > Qualitative Assay Threshold Parameters
Assay Index 2:
High Limit: 10000
Low Limit: 10000

Assay Index 6:
High Limit: 10000
Low Limit: 10000

Assay Index 7:
High Limit: 10000
Low Limit: 10000

Note: Assay 5 is Control.

Ref: S-RD-DOUT-00230 SARS-CoV-2 Ab Assay Proc Spec

'''

from __future__ import absolute_import
from framework.assay_general.constants import WHOLE_BLOOD_FILTER
from framework.immuno.base_test_covid_sero import BaseTestCovidSero
from framework.immuno.immuno_constants import (COVID_POSITIVE, SARS_CoV2_S1_S1,
                                               SARS_CoV2_Ab, AOS)

COVID_SERO_LOW_AND_HIGH_LIMITS_EQUAL_FILE1 = ('covid_binaries/covid_sero'
                                              '/Master_Covid_Sero_1000243_low_and_high_limits_equal.lct')


class TestCovidAboveHighLimit(BaseTestCovidSero):


    def test_Covid_Sero_capillary_positive_zone_3(self):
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
            In this case the result is above high limit
            specified in the lot file.

        .. note:: This test does not validate the actual result it merely
                  registers that a result was returned.


        '''
        # Copy the appropriate Lot file from those available.
        assert self.overwrite_and_program_new_lot_file(
            lct_file_path=COVID_SERO_LOW_AND_HIGH_LIMITS_EQUAL_FILE1), 'Error programming new tag.'

        self.logging.info(
            '*** Test Start: Covid serology simulated system test - Verifying positive capillary result - Zone 3.')

        self.covid_sero_setup_no_patient_details(sample='Capillary', ohct_filter=WHOLE_BLOOD_FILTER)

        verdict = self.run_covid_sequence()

        self.complete_to_end()

        assert verdict, 'COVID failed to generate result - Check if QOS is negative.'

        assay_name_2, assay_name_6, assay_name_7, result_2, result_6, result_7 = self.get_covid_sero_qualitative_result_from_TR()

        ERROR_MESSAGE = "ERROR: Assay name is {1} should be {0} and result is {2} should be POSITIVE."

        assert (assay_name_2 == SARS_CoV2_S1_S1 and result_2 == COVID_POSITIVE), ERROR_MESSAGE.format(
            SARS_CoV2_S1_S1, assay_name_2, result_2)

        assert (assay_name_6 == SARS_CoV2_Ab and result_6 == COVID_POSITIVE), ERROR_MESSAGE.format(
            SARS_CoV2_Ab, assay_name_6, result_6)

        assert (assay_name_7 == AOS and result_7 == COVID_POSITIVE), ERROR_MESSAGE.format(
            AOS, assay_name_7, result_7)

        self.logging.info(
            '*** Test Complete: Covid serology simulated system test - Verifying positive capillary result - Zone 3.')

