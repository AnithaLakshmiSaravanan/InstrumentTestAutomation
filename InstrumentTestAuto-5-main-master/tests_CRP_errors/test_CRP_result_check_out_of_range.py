'''Test for CRP assay - Result Check Out of Range.

This test verifies that the instrument correctly handles cases where the final signal
from all channels is outside the threshold check limit specified in the lot file.

Key Features:
- Validates result check threshold error handling
- Verifies error detection and test abortion behavior
- Ensures proper error message display

Reference: S-RD-DOUT-00166 CRP Proc Spec
'''

from __future__ import absolute_import
from framework.assay_general.constants import ANIM_MIN_WAIT, WHOLE_BLOOD_FILTER
from framework.immuno.base_test_crp import BaseTestCRP
from framework.immuno.immuno_constants import (SPSC_COMMAND_ACCEPTED, ERROR, QOS_COMMAND, ERROR_THRESH_CHECK_FAILED,
                                               CRP_HEADER_FILE)

CRP_RESULT_CHECK_LIMITS_FILE_1 = "crp_binaries/assay_processing_lcfs/Master_CRP_1000243_result_check_limits.lct"


class TestCRPResultOutOfThresholdRange(BaseTestCRP):


    def run_crp_sequence_signal_out_of_threshold_range(self):
        """Execute CRP test sequence with signal out of threshold range.

        This method runs the CRP test sequence and verifies that the system
        correctly detects when signals are outside the threshold range.

        Returns:
            bool: True if error is detected, False otherwise
        """
        self._turn_on_sample_leds()

        self.wait_for_serial_output(SPSC_COMMAND_ACCEPTED,
                                    timeout=240,
                                    error_condition=ERROR)

        self.wait_for_serial_output(QOS_COMMAND,
                                    test_step=False,
                                    timeout=60)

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
            1. Program new lot file with result check limits configuration
            2. Setup CRP test with patient details
            3. Run test sequence with out-of-range signals
            4. Verify error detection and handling
            5. Validate test completion status

        Expected Results:
            - System should detect signals out of threshold range
            - Appropriate error message should be displayed
            - Test should be aborted
            - Test should be marked as invalid
        """
        assert self.overwrite_and_program_new_lot_file(lct_file_path=CRP_RESULT_CHECK_LIMITS_FILE_1), 'Error programming new tag.'

        self.logging.info('*** Test Start: CRP simulated system test - Result Check out of range.')

        self.crp_setup_with_patient_details(sample='Capillary', ohct_filter=WHOLE_BLOOD_FILTER)

        verdict = self.run_crp_sequence_signal_out_of_threshold_range()

        self.sleep(ANIM_MIN_WAIT)

        self.clear_error_and_complete_to_end()

        assert verdict, 'ERROR: Error not detected or timeout is incorrect'

        assert self.is_last_test_invalid(), "Expected invalid test result"

        self.logging.info('*** Test Complete: CRP simulated system tests - Result Check out of range.')
