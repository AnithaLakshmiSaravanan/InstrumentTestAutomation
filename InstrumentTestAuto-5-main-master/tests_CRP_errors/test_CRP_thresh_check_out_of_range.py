'''Test for CRP assay - Threshold Check Out of Range.

This test verifies that the instrument correctly handles cases where the final signal
from all channels is outside the limits specified in the THRESH_CHECK command.

Key Features:
- Validates threshold check error handling
- Verifies error detection and test abortion
- Ensures proper error message display
- Tests modified threshold limits configuration

Note: The lot file has been modified in the lot calibration tag generator tool
under Script tab for the result check command from:
THRESH_CHECK 0 557 563 0 1000;
to:
THRESH_CHECK x 525 540 -1500 15000;
for all channels to account for a more varied range of signal from on strip LEDs.
However, this test uses the original THRESH_CHECK limits to force the error:
THRESH_CHECK 0 525 540 0 50;

Reference: S-RD-DOUT-00166 CRP Assay Proc Spec
'''

from __future__ import absolute_import
from framework.assay_general.constants import ANIM_MIN_WAIT
from framework.immuno.base_test_crp import BaseTestCRP
from framework.immuno.immuno_constants import (SPSC_COMMAND_ACCEPTED, ERROR,
                                               ERROR_THRESH_CHECK_FAILED, CRP_HEADER_FILE)

CRP_MOD_THRESH_LIMITS_FILE1 = 'crp_binaries/assay_processing_lcfs/Master_CRP_1000243_thresh_check_limits_mod.lct'


class TestCRPResultOutOfThresholdRange(BaseTestCRP):


    def run_crp_sequence_signal_out_of_threshold_range(self):
        """Execute CRP test sequence with signal out of threshold range.

        This method runs the CRP test sequence and verifies that the system
        correctly detects when signals are outside the threshold range.

        Returns:
            bool: True if error is detected, False otherwise
        """
        self._wait_for_heating_complete()

        self._simulate_bladder_movements()

        self._wait_for_head_homed_ack()

        self._turn_off_leds()

        self.wait_for_serial_output(SPSC_COMMAND_ACCEPTED,
                                    timeout=240,
                                    error_condition=ERROR)

        result = self.wait_for_serial_output(ERROR_THRESH_CHECK_FAILED,
                                             test_step=False,
                                             timeout=30)

        return result

    def test_crp_result_out_of_threshold_range(self):
        """Verify CRP assay behavior with signals out of threshold range.

        This test verifies that the instrument correctly handles cases where
        the final signals from all channels are outside the threshold range
        specified in the lot file.

        Steps:
            1. Program new lot file with threshold check limits configuration
            2. Setup CRP test with patient details
            3. Run test sequence with out-of-range signals
            4. Verify error detection and handling
            5. Validate test completion status

        Expected Results:
            - System should detect signals out of threshold range
            - Appropriate error message should be displayed
            - Test should be aborted
            - Error should be cleared successfully
        """
        assert self.overwrite_and_program_new_lot_file(lct_file_path=CRP_MOD_THRESH_LIMITS_FILE1), 'Error programming new tag.'

        self.logging.info('*** Test Start: CRP simulated system test - Thresh Check out of range.')

        self.crp_setup_with_patient_user_setup(sample='Capillary')

        verdict = self.run_crp_sequence_signal_out_of_threshold_range()

        self.sleep(ANIM_MIN_WAIT)

        self.clear_error_and_complete_to_end(wait_for_test_screen=False,
                                             finish_from_test_result=False,
                                             open_the_door=False)

        assert verdict, 'FAIL: Error not detected or timeout is incorrect'

        self.logging.info('*** Test Complete: CRP simulated system test - Thresh Check out of range.')

