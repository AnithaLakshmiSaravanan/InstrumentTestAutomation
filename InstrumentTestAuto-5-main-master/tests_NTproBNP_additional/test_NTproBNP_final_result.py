"""
NT-proBNP Assay Test - Capillary Sample

This script defines a test for the NT-proBNP assay using a capillary blood sample.
The test simulates the NT-proBNP assay process and validates that:
- The assay generates a result.
- The final result is accurate and within the specified analytical limits.

"""

from __future__ import absolute_import
from framework.assay_general.constants import WHOLE_BLOOD_FILTER
from framework.immuno.base_test_NTproBNP import BaseTestNTproBNP


class TestNTproBNPCapillary(BaseTestNTproBNP):

    def test_NTproBNP_capillary(self):
        """
        Simulated system test for NT-proBNP using capillary samples.

        This test verifies the NT-proBNP process by simulating the steps
        required to obtain a result on screen. It ensures that the system
        processes the sample and returns a result.

        Procedure:
        1. Setup with patient details (Capillary sample type).
        2. Run NT-proBNP sequence.
        3. Complete the test sequence.
        4. Verify the result is displayed.

        Note: This test confirms that a result was returned but does not validate the actual result value.
        """

        self.logging.info('*** Test Start: NT-proBNP simulated system test - final result.')

        self.NTproBNP_setup_with_patient_details(sample='Capillary', ohct_filter=WHOLE_BLOOD_FILTER)

        verdict = self.run_NTproBNP_sequence()

        self.complete_to_end()

        assert verdict, 'NT-proBNP failed to generate result - Check if QOS is negative.'

        calibrated_values = self.get_calibrated_NTproBNP_assay_values()

        high_assay_result, _ = self.calculate_average_of_high_signals(calibrated_values)

        analytical_limits_pgml = self.get_analytical_limits_from_lotfile(result_index_number=4)

        final_result_pgml = self.get_final_result_from_tr(block_number=3)

        analytical_limits_ngL = self.get_analytical_limits_from_lotfile(result_index_number=4)

        final_result_ngL = self.get_final_result_from_tr(block_number=3)

        assert final_result_pgml == round(high_assay_result, 1), "Incorrect final result in TR"

        assert (analytical_limits_pgml["min_analytical_units"] < final_result_pgml
                < analytical_limits_pgml[
                    "max_analytical_units"]), "Final result is outside analytical limits, expected to be in range"

        assert final_result_ngL == round(high_assay_result, 1), "Incorrect final result in TR"

        assert (analytical_limits_ngL["min_analytical_units"] < final_result_ngL
                < analytical_limits_ngL[
                    "max_analytical_units"]), "Final result is outside analytical limits, expected to be in range"

        self.logging.info('*** Test Complete: NT-proBNP simulated system test - final result.')
