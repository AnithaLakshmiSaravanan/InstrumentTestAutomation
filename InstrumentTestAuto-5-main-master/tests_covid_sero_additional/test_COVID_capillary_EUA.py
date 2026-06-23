'''


Test for COVID Serology assay - Using Capillary sample type for EUA LCF.

Ref: S-RD-DOUT-00230 SARS-CoV-2 Ab Assay Proc Spec


Updated on 09 Dec 2020
@author: VB
'''

from __future__ import absolute_import
from framework.assay_general.constants import WHOLE_BLOOD_FILTER, NO_ERROR_CODE, FINGER_STICK_BLOOD
from framework.immuno.base_test_covid_sero import BaseTestCovidSero

COVID_SERO_EUA_MASTER_FILE1 = 'covid_binaries/covid_sero/Master_Covid_Sero_EUA_1000243.lct'

# HCT not displayed, SARS-CoV-2 S1-S1 qualitative not displayed, SARS-CoV-2 RBD-S1-1 qualitative not displayed
# SARS-CoV-2 RBD-S1-2 qualitative not displayed, Control Assay not displayed, SARS Cov2 Ab qualitative displayed.
NOT_DISPLAYED = 0
DISPLAYED = 1

# Result indexes for each assay
HCT_RESULT_IDX = 1
SARS_COV_2_S1_S1_RESULT_IDX = 2
SARS_COV_2_RBD_S1_1_RESULT_IDX = 3
SARS_CoV_2_RBD_S1_2_RESULT_IDX = 4
CONTROL_RESULT = 5
SARS_COV2_AB_RESULT_IDX = 6

EXPECTED_DISPLAYED_RESULT_ASSAYS_EUA = [NOT_DISPLAYED * HCT_RESULT_IDX,
                                        NOT_DISPLAYED * SARS_COV_2_S1_S1_RESULT_IDX,
                                        NOT_DISPLAYED * SARS_COV_2_RBD_S1_1_RESULT_IDX,
                                        NOT_DISPLAYED * SARS_CoV_2_RBD_S1_2_RESULT_IDX,
                                        NOT_DISPLAYED * CONTROL_RESULT,
                                        DISPLAYED * SARS_COV2_AB_RESULT_IDX]


class TestCovidSeroCapillaryEUA(BaseTestCovidSero):

    def test_Covid_Sero_capillary_EUA(self):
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
        When a capillary sample is applied
        When the door is closed
        When the fluid detects are triggered
        When a suitable illumination profile is given
        Then an appropriate COVID result is displayed

    .. note:: This test does not validate the actual result it merely
              registers that a result was returned.


    '''

        # Copy the appropriate Lot file from those available.
        assert self.overwrite_and_program_new_lot_file(lct_file_path=COVID_SERO_EUA_MASTER_FILE1), ('Error programming '
                                                                                                    'new tag.')

        self.logging.info(
            '*** Test Start: Covid serology EUA simulated system test - Capillary.')

        self.covid_sero_setup_no_patient_details(sample='Capillary', ohct_filter=WHOLE_BLOOD_FILTER)

        verdict = self.run_covid_sequence()

        self.complete_to_end()

        assert verdict, 'COVID failed to generate result - Check if QOS is negative.'

        result = self._verify_sample_type_and_error_code(error_code_expected=NO_ERROR_CODE,
                                                         sample_type_expected=FINGER_STICK_BLOOD)

        assert result, 'ERROR: Failed to verify Sample type and Error Code.'

        displayed_assays = self.get_displayed_results_from_tr()

        self.logging.info('Displayed assays from TR: {}'.format(displayed_assays))

        self.logging.info('Expected Displayed assays: {}'.format(EXPECTED_DISPLAYED_RESULT_ASSAYS_EUA))

        assert (displayed_assays == EXPECTED_DISPLAYED_RESULT_ASSAYS_EUA), 'FAIL: Wrong assays displayed.'

        self.logging.info(
            '*** Test Complete: Covid serology EUA simulated system test - Capillary.')
