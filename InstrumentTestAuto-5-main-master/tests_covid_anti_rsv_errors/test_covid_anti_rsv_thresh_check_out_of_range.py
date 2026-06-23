"""
This script checks if the Covid Antigen & RSV assays correctly identifies and handles scenarios where the measured
signals from the assay are outside the defined limits.
It specifically uses the THRESH_CHECK command's limits to
ensure the instrument can appropriately abort and report an error.
"""

from __future__ import absolute_import
from framework.assay_general.constants import ANIM_MIN_WAIT
from framework.immuno.base_test_covid_antigen_rsv import BaseTestCovidAntiRSV
from framework.immuno.immuno_constants import (SPSC_COMMAND_ACCEPTED, ERROR, ERROR_THRESH_CHECK_FAILED)

COVID_ANTIGEN_RSV_MOD_THRESH_LIMITS = 'covid_rsv_binaries/Master_Covid_Anti_RSV_1000243_thresh_check_limits_mod.lct'


class TestCovidAntiRSVResultOutOfThresholdRange(BaseTestCovidAntiRSV):

    def run_covid_antigen_rsv_sequence_signal_out_of_threshold_range(self):
        self._simulate_bladder_movements()

        self._turn_off_leds()

        self.wait_for_serial_output(SPSC_COMMAND_ACCEPTED,
                                    timeout=240,
                                    error_condition=ERROR)

        result = self.wait_for_serial_output(ERROR_THRESH_CHECK_FAILED,
                                             test_step=False,
                                             timeout=60)

        return result

    def test_covid_anti_rsv_result_out_of_threshold_range(self):
        """
        Executes the Covid antigen & RSV assays sequence and checks if the final signals are
        outside the predefined threshold limits.

        Returns:
            bool: True if the error signal indicating a threshold check failure is received,
            otherwise False.
        """

        # Copy the appropriate Lot file from those available.
        assert self.overwrite_and_program_new_lot_file(
            lct_file_path=COVID_ANTIGEN_RSV_MOD_THRESH_LIMITS), 'Error programming new tag.'

        self.logging.info('*** Test Start: Covid Antigen/RSV simulated system test - Thresh Check out of range.')

        self.covid_antigen_rsv_setup_with_patient_user_setup()

        verdict = self.run_covid_antigen_rsv_sequence_signal_out_of_threshold_range()

        self.sleep(ANIM_MIN_WAIT)

        self.clear_error_and_complete_to_end(wait_for_test_screen=False,
                                             finish_from_test_result=False,
                                             open_the_door=False)

        assert verdict, 'FAIL: Error not detected or timeout is incorrect'

        self.logging.info('*** Test Complete: Covid Antigen/RSV simulated system test - Thresh Check out of range.')
