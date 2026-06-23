"""
Test for NT-proBNP assay (Capillary sample type).

This test verifies the following requirements:
- The instrument applies calibration from the Lot Calibration File to the Haematocrit value.
- The instrument checks if the calibrated Haematocrit result is within specified limits.
- The instrument aborts the test and shows an error if the calibrated result is inconsistent with the specified sample.

Referenced Specification:
- NT-proBNP Assay Proc Spec (S-RD-DOUT-00713).
"""
from __future__ import absolute_import
from framework.assay_general.constants import WHOLE_BLOOD_FILTER, FINGER_STICK_BLOOD
from framework.immuno.base_test_NTproBNP import BaseTestNTproBNP
from framework.immuno.immuno_calculations import TestQOSCalculations
from framework.immuno.immuno_constants import ASSAY_NR_1, ASSAY_NR_3, ASSAY_NR_2, ASSAY_NR_4, ASSAY_NR_5


class TestNTproBNPCalibration(BaseTestNTproBNP):
    TQOSC = TestQOSCalculations()

    def test_NTproBNP_calibration(self):
        """
        Simulated system test for NT-proBNP.

        Verifies that NT-proBNP calibration is correctly applied using the calibration table 
        from the Lot Calibration File. The test ensures that the system processes the sample 
        and returns a result.

        Procedure:
        1. Setup with patient details (Capillary sample type).
        2. Run NT-proBNP sequence.
        3. Complete the test sequence.
        4. Verify calibration on measured signals.

        Note: This test confirms a result was returned but does not validate the actual result value.
        """

        self.logging.info(
            '*** Test Start: NT-proBNP simulated system test - '
            'verifying calibration table from Lot File is applied correctly')

        self.NTproBNP_setup_with_patient_details(sample='Capillary', ohct_filter=WHOLE_BLOOD_FILTER)

        verdict = self.run_NTproBNP_sequence()

        self.complete_to_end()

        assert verdict, 'NT-proBNP failed to generate result - Check if QOS is negative.'

        assay_params = self._get_cal_information_from_auditlog_file(num_of_assays=5,
                                                                    sample_type=FINGER_STICK_BLOOD,
                                                                    hct_assay=True)

        ERROR_MESSAGE = "FAIL: Calibration not applied correctly to assay index {} measured signal."

        assert self.compare_calculated_assay_calibration(assay_params[0], ASSAY_NR_1), ERROR_MESSAGE.format(ASSAY_NR_1)

        assert self.compare_calculated_assay_calibration(assay_params[1], ASSAY_NR_2), ERROR_MESSAGE.format(ASSAY_NR_2)

        assert self.compare_calculated_assay_calibration(assay_params[2], ASSAY_NR_3), ERROR_MESSAGE.format(ASSAY_NR_3)

        assert self.compare_calculated_assay_calibration(assay_params[3], ASSAY_NR_4), ERROR_MESSAGE.format(ASSAY_NR_4)

        assert self.compare_calculated_assay_calibration(assay_params[4], ASSAY_NR_5), ERROR_MESSAGE.format(ASSAY_NR_5)

        self.logging.info(
            '*** Test Complete: NT-proBNP simulated system test - '
            'verifying calibration table from Lot File is applied correctly')
