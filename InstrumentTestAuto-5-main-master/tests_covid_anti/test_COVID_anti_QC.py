"""
Test for Covid Antigen assay - Using QC sample type.

S-RD-DOUT-00229: SARS-CoV-2 Antigen Assay Processing Specification

"""
from __future__ import absolute_import
from __future__ import print_function
from framework.assay_general.constants import LIQUID_CONTROL, NO_ERROR_CODE, QC_TEST
from framework.immuno.base_test_covid_antigen import BaseTestCovidAnti
from framework.immuno.immuno_constants import QC_LEVEL_2_LOT_NUMBER_COVID_AG


class TestCovidAntiQC(BaseTestCovidAnti):

    def test_COVID_anti_QC(self):
        """
        Simulates a Quality Control (QC) test for the Covid Antigen assay.

        This test follows the process of performing a QC test to ensure that the system
        operates correctly and returns expected results.
        The QC procedure involves:
        1. Setting up the QC test with a predefined QC lot number (Negative).
        2. Executing the Covid Antigen assay sequence.
        3. Completing the test to ensure proper instrument behavior.
        4. Verifying that the result summary, sample type, and error code match expected values.

        Note: This test does not validate the actual assay result but checks that
        the system correctly follows the procedural steps for a QC test.

        Assertions:
            - The QC test process runs successfully without errors.
            - The reconstructed QC lot number matches the expected lot number.
            - The test purpose is identified as a QC test.
            - The sample type is Liquid Control, and the error code indicates no error.
        """

        self.logging.info(
            '*** Test Start: Covid Antigen simulated system test - QC.')

        self.qc_setup_covid_ag(lot_number=QC_LEVEL_2_LOT_NUMBER_COVID_AG)

        verdict = self.run_covid_antigen_sequence()

        self.complete_to_end()

        assert verdict, 'QC test failed'

        test_purpose_result_summary = self._verify_test_purpose_from_tr(expected_test_purpose=QC_TEST)

        assert test_purpose_result_summary, "ERROR: incorrect test purpose recorded in test result"

        reconstructed_qc_lot_number = self.reconstruct_qc_lot_number_result_summary()

        print('Reconstructed qc lot number is {}'.format(reconstructed_qc_lot_number))

        assert reconstructed_qc_lot_number == QC_LEVEL_2_LOT_NUMBER_COVID_AG, (
            'QC lot number entered {} does not match to the QC lot number constructed from result summary {}'
            .format(QC_LEVEL_2_LOT_NUMBER_COVID_AG, reconstructed_qc_lot_number))

        result = self._verify_sample_type_and_error_code(error_code_expected=NO_ERROR_CODE,
                                                         sample_type_expected=LIQUID_CONTROL)

        assert result, 'ERROR: Failed to verify Sample type and Error Code.'

        self.logging.info(
            '*** Test Complete: Covid Antigen simulated system test - QC')
