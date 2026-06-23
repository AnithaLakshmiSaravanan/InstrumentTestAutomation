"""
This script defines a test for the Covid antibody assay using a plasma sample

Ref: S-RD-DOUT-00230 SARS-CoV-2 Antibody Assay Processing Specification

"""
from __future__ import absolute_import
from framework.assay_general.constants import NO_ERROR_CODE, PLASMA
from framework.immuno.base_test_covid_sero import BaseTestCovidSero

COVID_SERO_EUA_MASTER_FILE1 = 'covid_binaries/covid_sero/Master_Covid_Sero_EUA_1000243.lct'


class TestCovidSeroPlasmaEUA(BaseTestCovidSero):

    def test_Covid_Sero_EUA_plasma(self):

        """
        This test simulates the process of running a Covid antibody assay with a plasma sample.
         It verifies that the system detects and processes the sample and
        that a Covid antibody result is returned and displayed on screen.

        Test Scenario:
            1. Program the lot file for the EUA version.
            2. Set up the test for Covid antibody using a plasma sample.
            3. Run the Covid antibody sequence and generate a result.
            4. Verify that the correct sample type and error codes are returned.
            5. Confirm that the result is successfully generated.

        Assertions:
            - The system successfully generates and displays a result.
            - The sample type and error code are verified as expected.

        Raises:
            AssertionError: If the result generation or sample verification fails.
        """

        # Copy the appropriate Lot file from those available.
        assert self.overwrite_and_program_new_lot_file(lct_file_path=COVID_SERO_EUA_MASTER_FILE1), ('Error programming '
                                                                                                    'new tag.')

        self.logging.info(
            '*** Test Start: Covid serology simulated system test - Plasma - EUA.')

        self.covid_sero_setup_no_patient_details()

        verdict = self.run_covid_sequence()

        self.complete_to_end()

        assert verdict, 'COVID failed to generate result - Check if QOS is negative.'

        result = self._verify_sample_type_and_error_code(error_code_expected=NO_ERROR_CODE,
                                                         sample_type_expected=PLASMA)

        assert result, 'ERROR: Failed to verify Sample type and Error Code.'

        self.logging.info(
            '*** Test Complete: Covid serology simulated system test - Plasma - EUA.')
