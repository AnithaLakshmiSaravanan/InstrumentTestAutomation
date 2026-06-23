"""
Test for Covid Antigen & RSV Assay - QC Sample

This script defines a test for the COVID Antigen and RSV assay using a QC sample.
The test verifies that the system processes the QC sample correctly, records the expected
test purpose, and validates sample type and error code.

Reference: S-RD-DOUT-00552 - SARS-CoV-2 & RSV Assay Processing Specification.
"""
from __future__ import absolute_import
from framework.assay_general.constants import NO_ERROR_CODE, LIQUID_CONTROL
from framework.immuno.base_test_covid_antigen_rsv import BaseTestCovidAntiRSV
from framework.immuno.immuno_constants import QC_LEVEL_2_LOT_NUMBER_COVID_AG_RSV


class TestCovidAntiRSVQC(BaseTestCovidAntiRSV):

    def test_covid_anti_rsv_QC(self):
        """
         Simulated system test for Covid Antigen & RSV QC process.

         This test verifies the QC process for the Covid Antigen & RSV assay.

          It ensures:
         - The instrument follows the QC protocol.
         - A result is generated and displayed.
         - The recorded test purpose matches the expected QC test purpose.
         - The sample type and error code are validated.

         Test Flow:
             1. Set up the QC test using the specified QC lot number (Negative QC).
             2. Execute the assay sequence.
             3. Verify the test purpose is 'TEST_PURPOSE_QC'.
             4. Validate the sample type and error code.

         Assertions:
             - The system generates a result.
             - The test purpose matches 'TEST_PURPOSE_QC'.
             - The sample type and error code match expected values.

         Raises:
             AssertionError: If any of the verification steps fail.
         """

        self.logging.info('*** Test Start: Covid Antigen/RSV simulated system test - QC.')

        self.qc_setup_covid_ag_rsv(lot_number=QC_LEVEL_2_LOT_NUMBER_COVID_AG_RSV)

        verdict = self.run_covid_antigen_rsv_sequence()

        self.complete_to_end()

        assert verdict, 'QC test failed'

        test_purpose_result_summary = self._get_test_purpose_result_summary()

        assert test_purpose_result_summary == 'TEST_PURPOSE_QC', ("Expected Test purpose is 'TEST_PURPOSE_QC',"
                                                                  " actual Test purpose in result summary is {}"
                                                                  .format(test_purpose_result_summary))

        result = self._verify_sample_type_and_error_code(error_code_expected=NO_ERROR_CODE,
                                                         sample_type_expected=LIQUID_CONTROL)

        assert result, 'ERROR: Failed to verify Sample type and Error Code.'

        self.logging.info('*** Test Complete: Covid Antigen/RSV simulated system test - QC.')
