"""
This script runs a quality control (QC) test for the SARS-CoV-2 Antigen Ultra Pooled assay
as described in the following processing specification:

S-RD-DOUT-00690 SARS-CoV-2 Ag Ultra Assay Processing Specification
"""
from __future__ import absolute_import
from framework.assay_general.constants import NO_ERROR_CODE, LIQUID_CONTROL, QC_TEST
from framework.immuno.base_test_covid_antigen_ultra_pooled import BaseTestCovidAntiUltraPooled
from framework.immuno.immuno_constants import QC_LEVEL_2_LOT_NUMBER_COVID_AG_ULTRA_POOLED


class TestCovidAntiUltraPooledQC(BaseTestCovidAntiUltraPooled):

    def test_covid_anti_ultra_pooled_QC(self):
        """
           Execute the simulated QC test for the SARS-CoV-2 Antigen Ultra Pooled assay.

           This method follows a series of steps to simulate a QC run of the SARS-CoV-2 Antigen Ultra Pooled assay.
           It includes the setup, execution, and verification of the test sequence, culminating in the retrieval
           of a result displayed on the instrument screen.
           The method verifies that the instrument successfully
           completes the QC test process without errors.

           The process includes:
               1. Setting up the QC test with a predefined QC lot number (Negative).
               2. Running the Covid Antigen Ultra Pooled assay sequence.
               3. Completing the test to ensure proper instrument behavior.
               4. Verifying the result summary and error codes.

           This test does not validate the actual assay result but checks that the system
           correctly follows the procedural steps of a QC test.

           Assertions: - The QC test process runs successfully without errors. - The test purpose is correctly
           identified as QC test.
           - The sample type (Liquid Control) and error code (No error code) match the
           expected values for a QC test.
        """
        self.logging.info(
            '*** Test Start: Covid Antigen Ultra Pooled simulated system test - QC.')

        self.qc_setup_covid_antigen_ultra_pooled_no_fluid_move(lot_number=QC_LEVEL_2_LOT_NUMBER_COVID_AG_ULTRA_POOLED)

        verdict = self.run_covid_antigen_ultra_pooled_sequence()

        self.complete_to_end()

        assert verdict, 'FAIL: QC test failed'

        test_purpose_result_summary = self._verify_test_purpose_from_tr(expected_test_purpose=QC_TEST)

        assert test_purpose_result_summary, "ERROR: incorrect test purpose recorded in test result"

        result = self._verify_sample_type_and_error_code(error_code_expected=NO_ERROR_CODE,
                                                         sample_type_expected=LIQUID_CONTROL)

        assert result, 'ERROR: Failed to verify Sample type and Error Code.'

        self.logging.info(
            '*** Test Complete: Covid Antigen Ultra Pooled simulated system test - QC')
