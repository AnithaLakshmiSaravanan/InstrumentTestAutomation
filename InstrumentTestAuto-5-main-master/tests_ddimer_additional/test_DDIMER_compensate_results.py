"""
Test for D-Dimer assay Hct compensation using Capillary sample.

This test verifies that the D-Dimer sequence correctly applies  (Hct)
Compensation Parameters from the (LCF) to adjust the
D-dimer value for the effect of Hct, as required by DDAP 122.

Reference: S-RD-DOUT-00141 D-dimer Assay Proc Spec.
"""

from __future__ import absolute_import
from framework.assay_general.constants import WHOLE_BLOOD_FILTER
from framework.immuno.base_test_ddimer import BaseTestDDimer


class TestDdimerCompensation(BaseTestDDimer):


    def test_DDIMER_compensation(self):
        """
        Validates Hct compensation in D-Dimer assay using a Capillary sample.

        This test verifies that the instrument correctly applies Hct Compensation
        Parameters from the Lot Calibration File to adjust the D-dimer value.

        Raises:
            AssertionError: If the D-Dimer result is not generated, or if the
                            compensated D-dimer value does not match the instrument output.
        """
        
        self.logging.info(
            '*** Test Start: DDIMER simulated system test - Verifying DDAP 122.')

        self.ddimer_setup_no_patient_details(sample='Capillary', ohct_filter=WHOLE_BLOOD_FILTER)
         
        verdict = self.run_ddimer_sequence()
         
        self.complete_to_end()

        assert verdict, 'FAIL: DDIMER failed to generate result - Check if QOS is negative.'

        # extract sample type and hct compensation results from auditlog
        mes_file = self.get_information_from_auditlog_file()

        sample_type = mes_file.sample_type()
        assay_comp_results_3 = mes_file.get_assay_compensation_results("3")
        HCT_percent_value = mes_file.hct_percent_value()

        # extract hct compensation parameters from lcf to calculate comp factor

        assay_params_3 = self.get_hct_comp_params_from_lot_file_for_assay(assay_index="3")

        comp_factor_3 = self.calculate_compensation_factor(assay_params_3, HCT_percent_value, sample_type)
        
        assert self.TQOSC.calculate_compensated_value(assay_comp_results_3, comp_factor_3), 'FAIL: Compensated result from test does not match final result from UUT.'

        self.logging.info(
            '*** Test Complete: DDIMER simulated system test - Verifying DDAP 122.')


