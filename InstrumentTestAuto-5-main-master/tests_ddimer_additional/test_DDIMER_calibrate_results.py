"""
Test for D-Dimer assay calibration table application using a capillary sample.

This test verifies the correct application of the calibration table from the
 (LCF) to the optical signals for each assay (HCT, D-Dimer Assay 2, D-Dimer Assay 3).
The calibration ensures optical signals are translated into meaningful assay values.
"""

from __future__ import absolute_import
from typing import List, Tuple
from framework.assay_general.constants import WHOLE_BLOOD_FILTER, FINGER_STICK_BLOOD
from framework.immuno.base_test_ddimer import BaseTestDDimer
from framework.immuno.immuno_constants import ASSAY_NR_1, ASSAY_NR_2, ASSAY_NR_3



class TestDdimerCalibration(BaseTestDDimer):


    def test_DDIMER_calibration(self):
        """
         Validates the application of the calibration table to optical signals in the D-Dimer assay.

         This test verifies that the D-Dimer sequence correctly applies the calibration
         table from the lot calibration file to convert optical signals into assay values
         for HCT (Assay 1), D-Dimer (Assay 2), and D-Dimer (Assay 3).

         Raises:
             AssertionError: If the D-Dimer result is not generated, or if the
                             calibration is not correctly applied for any of the assays.
         """
        
        self.logging.info(
            '*** Test Start: DDIMER simulated system test - Verifying DDAP 118 and DDAP 119')

        self.ddimer_setup_no_patient_details(sample='Capillary', ohct_filter=WHOLE_BLOOD_FILTER)
         
        verdict = self.run_ddimer_sequence()

        self.complete_to_end()

        assert verdict, 'FAIL: DDIMER failed to generate result - Check if QOS is negative.'

        assay_params = self._get_cal_information_from_auditlog_file(num_of_assays=3,
                                                                    sample_type=FINGER_STICK_BLOOD,
                                                                    hct_assay=True)



        # Define assay indices and their corresponding parameters
        assay_indices: List[Tuple[int, int]] = [
            (0, ASSAY_NR_1),
            (1, ASSAY_NR_2),
            (2, ASSAY_NR_3)
        ]

        # Verify calibration for each assay index
        for param_index, assay_nr in assay_indices:
            assert self.compare_calculated_assay_calibration(assay_params[param_index], assay_nr), (
                f"Calibration not applied correctly to assay index {assay_nr} measured signal"
            )

        self.logging.info(
            '*** Test Complete: DDIMER simulated system test - Verifying DDAP 118 and DDAP 119.')


