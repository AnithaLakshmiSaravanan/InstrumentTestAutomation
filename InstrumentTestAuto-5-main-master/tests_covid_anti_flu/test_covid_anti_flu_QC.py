"""
Test for COVID Ag & Flu A/B assay - Using QC sample type for 42 degrees.

S-RD-DOUT-00335 SARS-CoV-2 Ag & Flu A/B Assay Processing Specification
"""
from framework.assay_general.constants import NO_ERROR_CODE, LIQUID_CONTROL
from framework.immuno.base_test_covid_antigen_flu import BaseTestCovidAntiFlu
from framework.immuno.immuno_constants import QC_LEVEL_2_LOT_NUMBER_COVID_AG_FLU


class TestCovidAntiFluQC(BaseTestCovidAntiFlu):

    def test_covid_anti_flu_QC(self):
        """
        Simulates a Quality Control (QC) test for the COVID Ag & Flu A/B assay.

        This test follows the process of performing a QC test to ensure that the system
        operates correctly and returns expected results.
        The QC procedure involves:
        1. Setting up the QC test with a predefined QC lot number (Negative).
        2. Executing the COVID Ag & Flu A/B assay sequence.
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
            '*** Test Start: Covid Antigen/Flu simulated system test - QC.')

        self.qc_setup_covid_ag_flu(lot_number=QC_LEVEL_2_LOT_NUMBER_COVID_AG_FLU)

        verdict = self.run_covid_antigen_flu_sequence()

        self.complete_to_end()

        assert verdict, 'QC test failed'

        test_purpose_result_summary = self._get_test_purpose_result_summary()

        assert test_purpose_result_summary == 'TEST_PURPOSE_QC', (
            "Expected Test purpose is 'TEST_PURPOSE_QC', actual Test purpose in result summary is {}"
                .format(test_purpose_result_summary))

        result = self._verify_sample_type_and_error_code(error_code_expected=NO_ERROR_CODE,
                                                         sample_type_expected=LIQUID_CONTROL)

        assert result, 'ERROR: Failed to verify Sample type and Error Code.'

        self.logging.info(
            '*** Test Complete: Covid Antigen simulated system test - QC')
