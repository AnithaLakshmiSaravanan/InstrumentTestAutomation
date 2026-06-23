"""
This test script verifies that the instrument can correctly detect an out-of-range Control Assay result for the Covid
Ag & Flu A/B Assay and handle the situation by throwing an error and aborting the test.
It uses a Lot of Calibration File with modified control threshold limits to simulate the out-of-range condition.

"""

from __future__ import absolute_import
from framework.immuno.base_test_covid_antigen_flu import BaseTestCovidAntiFlu


COVID_ANTI_FLU_42_CTRL_ASSAY_LIMITS_MOD = "covid_flu_binaries/covid_flu_42_binaries/Master_Covid_Anti_Flu_42_1000243_ctrl_thresh_limits_mod.lct"


class TestCovidAntiFluControlAssayOutOfRange(BaseTestCovidAntiFlu):

    def test_Covid_anti_flu_control_assay_out_of_range(self):
        """
              This test simulates a Covid Ag & Flu A/B assays and verifies that
              the instrument aborts the test and raises an error when the result from the
              Control Assay is outside the limits specified in the Lot Calibration File.

              """
        # Copy the appropriate Lot file from those available.
        assert self.overwrite_and_program_new_lot_file(lct_file_path=COVID_ANTI_FLU_42_CTRL_ASSAY_LIMITS_MOD
                                                       ), 'Error programming new tag.'
        self.logging.info(
            '*** Test Start: Covid antigen simulated system test - Control Assay out of range.')

        self.covid_antigen_flu_setup_no_patient_details()

        verdict = self.run_covid_antigen_flu_sequence(test_control_fail=True)

        self.clear_error_and_complete_to_end()

        assert verdict, 'COVID failed to generate result - Check if QOS is negative.'

        self.logging.info(
            '*** Test Complete: Covid antigen simulated system test - Control Assay out of range.')
