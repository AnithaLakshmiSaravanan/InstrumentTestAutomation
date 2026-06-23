"""
Test for Covid Pooled Antigen Assay - Using a Nasal sample type.

This test verifies the correct application of the calibration table from the lot calibration file to
the optical signals for each assay.
The calibration ensures that the optical signals are
translated into meaningful assay values for SARS-CoV-2 antigens and the control assay.

Key objectives of the test:
    - SARS-CoV-2 NP-Ag1 (Assay 1): Verify the calibration applied to obtain the SARS-CoV-2 NP-Ag1 value.
    - SARS-CoV-2 NP-Ag2 (Assay 2): Verify the calibration applied to obtain the SARS-CoV-2 NP-Ag2 value.
    - SARS-CoV-2 NP-Ag3 (Assay 3): Verify the calibration applied to obtain the SARS-CoV-2 NP-Ag3 value.
    - Control Assay (Assay 4): Verify the calibration applied to obtain the Control Assay value.
    - SARS-CoV-2 Ag (Assay 5): Verify the calibration applied to obtain the SARS-CoV-2 Ag value.

This test ensures calibration correctness for all 5 assays, where Assay 4 is the control assay.
"""

from __future__ import absolute_import
from framework.immuno.base_test_covid_antigen_pooled import BaseTestCovidAntiPooled
from framework.immuno.immuno_constants import NASAL_SWAB, ASSAY_NR_1, ASSAY_NR_2, ASSAY_NR_3, ASSAY_NR_4, ASSAY_NR_5

NUM_ASSAYS = 5


class TestCovidAntiPooledCalibration(BaseTestCovidAntiPooled):

    def test_Covid_Anti_pooled_calibration(self):
        """
        Simulated system test for the Covid Pooled Antigen assay to verify calibration of optical signals.

        This test steps through the antigen assay process using a nasal sample, applying the
        lot calibration file to convert optical signals into assay values.

        Test flow:
            1. Prepare the UUT (Unit Under Test) for antigen measurement.
            2. The UI is driven through console touch commands.
            3. The optical signals are generated, and the calibration table from the lot file
               is applied to get values for each of the five assays.
            4. The calibration is verified for:
                - SARS-CoV-2 NP-Ag1 (Assay 1)
                - SARS-CoV-2 NP-Ag2 (Assay 2)
                - SARS-CoV-2 NP-Ag3 (Assay 3)
                - Control Assay (Assay 4)
                - SARS-CoV-2 Ag (Assay 5)

        This test does not validate the actual assay results;
        it only verifies that the calibration was correctly applied to the optical signals.
        """

        self.logging.info(
            '*** Test Start: Covid antigen pooled simulated system test - Verifying calibration.')

        self.covid_pooled_antigen_setup_no_patient_details(num_of_patients_to_add=2, sample='Nasal')

        verdict = self.run_covid_antigen_sequence()

        self.complete_to_end()

        assert verdict, 'COVID antigen pooled test failed to generate result - Check if QOS is negative.'

        assay_params = self._get_cal_information_from_auditlog_file(num_of_assays=NUM_ASSAYS,
                                                                    sample_type=NASAL_SWAB)

        ERROR_MESSAGE = 'ERROR: Calibration not applied correctly to {} signal.'

        assert self.compare_calculated_assay_calibration(assay_params[0], ASSAY_NR_1), ERROR_MESSAGE.format(
            'SARS-CoV-2 NP-Ag1')

        assert self.compare_calculated_assay_calibration(assay_params[1], ASSAY_NR_2), ERROR_MESSAGE.format(
            'SARS-CoV-2 NP-Ag2')

        assert self.compare_calculated_assay_calibration(assay_params[2], ASSAY_NR_3), ERROR_MESSAGE.format(
            'SARS-CoV-2 NP-Ag3')

        assert self.compare_calculated_assay_calibration(assay_params[3], ASSAY_NR_4), ERROR_MESSAGE.format(
            'Control Assay')

        assert self.compare_calculated_assay_calibration(assay_params[4], ASSAY_NR_5), ERROR_MESSAGE.format(
            'SARS-CoV-2 Ag')

        self.logging.info(
            '*** Test Complete: Covid antigen pooled simulated system test - Verifying calibration.')
