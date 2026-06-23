'''
Test for Covid Sero assay - Using QC sample type using EUA LCF

S-RD-DOUT-00230 Covid Sero Assay Proc Spec

'''

from __future__ import absolute_import
from __future__ import print_function
from framework.assay_general.constants import PLASMA_FILTER, NO_ERROR_CODE, LIQUID_CONTROL
from framework.immuno.base_test_covid_sero import BaseTestCovidSero
from framework.immuno.immuno_constants import QC_LEVEL_2_LOT_NUMBER_COVID_AB

COVID_SERO_EUA_MASTER_FILE1 = 'covid_binaries/covid_sero/Master_Covid_Sero_EUA_1000243.lct'


class TestCovidSeroQCEUA(BaseTestCovidSero):


    def test_Covid_Sero_QC_EUA(self):
            '''Covid Sero EUA simulated system test - QC.

            This test steps through the Covid Sero QC test process to the point of
            getting a result on screen.

            The Test requires an instrumented device and strip.

            The strip detect sample detect and fluid detect points are controlled
            via the Pi breakout, the Strip used has a scanned image of the strip
            for edge detect and a barcode for the read.

            The UI is driven via the console touch command.

            This test assesses that the instrument is correctly following the steps of a QC Covid Sero test.

            .. note:: This test does not validate the actual result
            '''

            # Copy the appropriate Lot file from those available.
            assert self.overwrite_and_program_new_lot_file(lct_file_path=COVID_SERO_EUA_MASTER_FILE1), ('Error '
                                                                                                        'programming '
                                                                                                        'new tag.')

            self.logging.info(
                '*** Test Start: Covid Sero simulated system test - QC - EUA .')

            self.qc_setup_covid_ab(ohct_filter=PLASMA_FILTER)

            verdict = self.run_covid_sequence()

            self.complete_to_end()

            assert verdict, 'QC test failed'

            result = self._verify_sample_type_and_error_code(error_code_expected=NO_ERROR_CODE,
                                                             sample_type_expected=LIQUID_CONTROL)

            assert result, 'ERROR: Failed to verify Sample type and Error Code.'

            reconstructed_qc_lot_number = self.reconstruct_qc_lot_number_result_summary()

            print('Reconstructed qc lot number is {}'.format(reconstructed_qc_lot_number))

            assert reconstructed_qc_lot_number == QC_LEVEL_2_LOT_NUMBER_COVID_AB, (
                'QC lot number entered {} does not match to the QC lot number constructed from result summary {}'
                .format(QC_LEVEL_2_LOT_NUMBER_COVID_AB, reconstructed_qc_lot_number))

            test_purpose_result_summary = self._get_test_purpose_result_summary()

            assert test_purpose_result_summary == 'TEST_PURPOSE_QC', (
            "Expected Test purpose is 'TEST_PURPOSE_QC', actual Test purpose in result summary is {}".format(
                test_purpose_result_summary))

            self.logging.info(
                '*** Test Complete: Covid Sero simulated system test - QC - EUA')
