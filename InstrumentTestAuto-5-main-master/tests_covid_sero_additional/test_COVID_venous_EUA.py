'''

Test for COVID Serology assay - Using Venous sample type using EUA LCF

Ref: S-RD-DOUT-00230 SARS-CoV-2 Ab Assay Proc Spec

'''

from __future__ import absolute_import
from framework.assay_general.constants import WHOLE_BLOOD_FILTER, NO_ERROR_CODE, VENOUS_BLOOD
from framework.immuno.base_test_covid_sero import BaseTestCovidSero

COVID_SERO_EUA_MASTER_FILE1 = 'covid_binaries/covid_sero/Master_Covid_Sero_EUA_1000243.lct'


class TestCovidSeroVenousEUA(BaseTestCovidSero):

    def test_Covid_Sero_venous_EUA(self):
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
            When a venous sample is applied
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
            '*** Test Start: Covid serology EUA simulated system test - Venous.')

        self.covid_sero_setup_no_patient_details(sample='Venous', ohct_filter=WHOLE_BLOOD_FILTER)

        verdict = self.run_covid_sequence()

        self.complete_to_end()

        assert verdict, 'COVID failed to generate result - Check if QOS is negative.'

        result = self._verify_sample_type_and_error_code(error_code_expected=NO_ERROR_CODE,
                                                         sample_type_expected=VENOUS_BLOOD)

        assert result, 'ERROR: Failed to verify Sample type and Error Code.'

        self.logging.info(
            '*** Test Complete: Covid serology EUA simulated system test - Venous.')
