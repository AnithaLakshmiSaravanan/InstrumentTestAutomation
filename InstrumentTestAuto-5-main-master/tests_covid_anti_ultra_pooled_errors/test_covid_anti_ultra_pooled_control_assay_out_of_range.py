"""
This test script verifies that the instrument can correctly detect an out-of-range Control Assay result for the Covid
Antigen Ultra Pooled Assay and handle the situation by throwing an error and aborting the test.
It uses a Lot of Calibration File with modified control threshold limits to simulate the out-of-range condition.

"""
from __future__ import absolute_import
from framework.immuno.base_test_covid_antigen_ultra_pooled import BaseTestCovidAntiUltraPooled

COVID_ULTRA_POOLED_CTRL_ASSAY_LIMITS_MOD_FILE1 = ("covid_ultra_pooled_binaries/"
                                                  "Master_Covid_Ultra_Pooled_1000243_ctrl_thresh_limits_mod.lct")


class TestCovidAntiUltraPooledControlAssayOutOfRange(BaseTestCovidAntiUltraPooled):

    def test_covid_anti_ultra_pooled_control_assay_out_of_range(self):
        """
        This test simulates a Covid Antigen Ultra Pooled assay and verifies that
        the instrument aborts the test and raises an error when the result from the
        Control Assay is outside the limits specified in the Lot Calibration File.

        """

        self.logging.info(
            '*** Test Start: Covid antigen ultra pooled simulated system test - Control Assay out of range.')

        assert self.overwrite_and_program_new_lot_file(lct_file_path=COVID_ULTRA_POOLED_CTRL_ASSAY_LIMITS_MOD_FILE1), (
            'FAIL: Error programming new tag.')

        self.covid_antigen_ultra_pooled_setup_with_patient_details()

        verdict = self.run_covid_antigen_ultra_pooled_sequence(test_control_fail=True)

        self.clear_error_and_complete_to_end()

        assert verdict, 'FAIL:Covid Antigen Ultra pooled failed to generate result - Check if QOS is negative.'

        self.logging.info(
            '*** Test Complete: Covid antigen ultra pooled simulated system test - Control Assay out of range.')
