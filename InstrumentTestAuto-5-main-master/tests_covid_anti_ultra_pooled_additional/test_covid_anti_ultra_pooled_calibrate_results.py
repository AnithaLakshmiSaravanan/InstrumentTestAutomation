"""
Test for Covid Antigen Ultra Pooled assay - Using a Nasal sample type.

This test validates that the optical signal is correctly calibrated using the lot calibration file.
It verifies the calibration of two assays:
    1. The SARS-CoV-2 Ag assay (Assay 1)
    2. The Control Assay (Assay 2)

For each assay, the test ensures the correct application of the calibration table from the lot file to the optical
signal.

Reference: S-RD-DOUT-00690 - SARS-CoV-2 Ag Ultra Assay Processing Specification

"""

from __future__ import absolute_import
from framework.immuno.base_test_covid_antigen_ultra_pooled import BaseTestCovidAntiUltraPooled
from framework.immuno.immuno_calculations import TestQOSCalculations
from framework.immuno.immuno_constants import NASAL_SWAB, ASSAY_NR_1, ASSAY_NR_2

NUM_ASSAYS = 2


class TestCovidAntiUltraPooledCalibration(BaseTestCovidAntiUltraPooled):
    TQOSC = TestQOSCalculations()

    def test_covid_anti_ultra_pooled_calibration(self):
        """
        Covid Antigen Ultra Pooled simulated system test for optical signal calibration.

        This test steps through the Covid Antigen Ultra Pooled process and verifies that the
        calibration table from the lot file is correctly applied to the optical signals
        for the following assays:
            - SARS-CoV-2 Ag (Assay 1)
            - Control Assay (Assay 2)

        Key Process:
            1. Prepare the UUT (Unit Under Test) to measure the Covid Antigen Ultra Pooled using a nasal sample.
            2. Apply the sample, close the door, and simulate fluid detection.
            3. Trigger the illumination profile and proceed with the test until a result is returned.
            4. Verify that the calibration from the lot file is correctly applied to the optical signals
               for both Assay 1 (SARS-CoV-2 Ag) and Assay 2 (Control Assay).

        """

        self.logging.info(
            '*** Test Start: Covid antigen ultra pooled simulated system test - Verifying calibration.')

        self.covid_antigen_ultra_pooled_setup_with_patient_details()

        verdict = self.run_covid_antigen_ultra_pooled_sequence()

        self.complete_to_end()

        assert verdict, 'FAIL: Covid Antigen Ultra Pooled failed to generate result - Check if QOS is negative.'

        assay_params = self._get_cal_information_from_auditlog_file(num_of_assays=NUM_ASSAYS,
                                                                    sample_type=NASAL_SWAB)

        ERROR_MESSAGE = 'FAIL: Calibration not applied correctly to {} signal.'

        assert self.compare_calculated_assay_calibration(assay_params[0], ASSAY_NR_1), ERROR_MESSAGE.format(
            'SARS-CoV-2 Ag')

        assert self.compare_calculated_assay_calibration(assay_params[1], ASSAY_NR_2), ERROR_MESSAGE.format(
            'Control Assay')

        self.logging.info(
            '*** Test Complete: Covid antigen ultra Pooled simulated system test - Verifying calibration.')
