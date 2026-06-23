'''
Created on 29th April 2020

Test for COVID Serology assay - Using Capillary sample type.

This test verifies
that the HCT value is correctly calibrated using the lot cal file calibration table for HCT assay to obtain a HCT value,

the Optical signal is correctly calibrated using the lot cal file calibration table for SARS-CoV-2 S1-S1 to obtain a
SARS-CoV-2 S1-S1 value,

the Optical signal is correctly calibrated using the lot cal file calibration table for SARS-CoV-2 RBD-S1-1 to obtain
a SARS-CoV-2 RBD-S1-1 value,

the Optical signal is correctly calibrated using the lot cal file calibration table for SARS-CoV-2 RBD-S1-2 to obtain
a SARS-CoV-2 RBD-S1-2 value.

The optical signal is also correctly calibrated using the lot cal file
calibration table for Control Assay to obtain Control Assay value.

Ref: S-RD-DOUT-00230 SARS-CoV-2 Ab Assay Proc Spec

@author: TP
'''

from __future__ import absolute_import
from framework.assay_general.constants import WHOLE_BLOOD_FILTER, FINGER_STICK_BLOOD
from framework.immuno.base_test_covid_sero import BaseTestCovidSero
from framework.immuno.immuno_calculations import TestQOSCalculations
from framework.immuno.immuno_constants import (SARS_CoV2_S1_S1, SARS_CoV2_RBD_S1_1, SARS_CoV2_RBD_S1_2, ASSAY_NR_1,
                                               ASSAY_NR_2, ASSAY_NR_3, ASSAY_NR_4, ASSAY_NR_5, ASSAY_NR_6,
                                               SARS_CoV2_Ab)

NUM_ASSAYS = 6

class TestCovidSeroCalibration(BaseTestCovidSero):



    def test_Covid_Sero_calibration(self):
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
            When a sample is applied
            When the door is closed
            When the fluid detects are triggered
            When a suitable illumination profile is given
            the the calibration table from the lot file
            is applied to the measured Haematocrite value,
            the optical signal to obtain SARS-CoV-2 S1-S1 value,
            the optical signal to obtain SARS-CoV-2 RBD-S1 value,
            the optical signal to obtain SARS-CoV-2 RBD-S1 value,
            and to the optical signal to obtain control assay value.

        .. note:: This test does not validate the actual result it merely
                  registers that a result was returned.


        '''

        self.logging.info(
            '*** Test Start: Covid serology simulated system test - Verifying calibration.')

        self.covid_sero_setup_no_patient_details(sample='Capillary', ohct_filter=WHOLE_BLOOD_FILTER)

        verdict = self.run_covid_sequence()

        assert verdict, 'COVID failed to generate result - Check if QOS is negative.'

        self.complete_to_end()

        calibration_values = self._get_cal_information_from_auditlog_file(num_of_assays=NUM_ASSAYS,
                                                                          sample_type=FINGER_STICK_BLOOD,
                                                                          hct_assay=True)

        ERROR_MESSAGE = "ERROR: Calibration not applied correctly to {} measured signal."

        assert self.compare_calculated_assay_calibration(calibration_values[0], ASSAY_NR_1), ERROR_MESSAGE.format(
            "HCT")

        assert self.compare_calculated_assay_calibration(calibration_values[1], ASSAY_NR_2), ERROR_MESSAGE.format(
            SARS_CoV2_S1_S1)

        assert self.compare_calculated_assay_calibration(calibration_values[2], ASSAY_NR_3), ERROR_MESSAGE.format(
            SARS_CoV2_RBD_S1_1)

        assert self.compare_calculated_assay_calibration(calibration_values[3], ASSAY_NR_4), ERROR_MESSAGE.format(
            SARS_CoV2_RBD_S1_2)

        assert self.compare_calculated_assay_calibration(calibration_values[4], ASSAY_NR_5),ERROR_MESSAGE.format(
            "Control Assay signal.")

        assert self.compare_calculated_assay_calibration(calibration_values[5], ASSAY_NR_6), ERROR_MESSAGE.format(
            SARS_CoV2_Ab)

        self.logging.info(
            '*** Test Complete: Covid serology simulated system test - Verifying calibration.')

