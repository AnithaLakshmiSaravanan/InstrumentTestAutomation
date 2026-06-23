"""
Test for HbA1C assay - Result Check Out of Range.

This test verifies that the instrument correctly handles cases where the final signal
from all channels is outside the threshold check limit specified in the lot file.

Key Features:
- Validates result check threshold error handling
- Verifies error detection and test abortion behavior
- Ensures proper error message display

Reference: S-RD-DOUT-00693 HbA1c Assay Processing Specification
"""

from __future__ import absolute_import

from framework.assay_general.constants import ANIM_MIN_WAIT, WHOLE_BLOOD_FILTER
from framework.immuno.base_test_hba1c import BaseTestHbA1c
from framework.immuno.immuno_constants import (SPSC_COMMAND_ACCEPTED, ERROR, ERROR_THRESH_CHECK_FAILED,
                                                QOS_OK_MESSAGE)

HBA1C_RESULT_CHECK_LIMITS_FILE_1 = "hba1c_binaries/assay_processing_lcfs/Master_HbA1c_1000243_result_check_limits.lct"


class TestHbA1cResultOutOfThresholdRange(BaseTestHbA1c):

    def run_HbA1c_sequence_signal_out_of_threshold_range(self) -> bool:
        """Execute HbA1C test sequence with signal out of threshold range.

           This method runs the HbA1C test sequence and verifies that the system
           correctly detects when signals are outside the threshold range.

           Returns:
               bool: True if error is detected, False otherwise
           """

        self._simulate_fluid_mov_in_all_channels_to_target_A_and_B()

        self.wait_for_serial_output(SPSC_COMMAND_ACCEPTED,
                                    timeout=120,
                                    error_condition=ERROR,
                                    test_step=True)

        if True:
            self._turn_on_sample_leds()
        else:
            self._turn_on_low_sample_leds()

        self.wait_for_serial_output(QOS_OK_MESSAGE,
                                    test_step=True,
                                    timeout=60)

        result = self.wait_for_serial_output(ERROR_THRESH_CHECK_FAILED,
                                             test_step=False,
                                             timeout=30)

        return result


    def test_Hb1c_result_out_of_threshold_range(self):
        """Verify HbA1C assay behavior with signals out of threshold range.

        This test verifies that the instrument correctly handles cases where
        the final signals from all channels are outside the threshold range
        specified in the lot file.

        Steps:
            1. Program new lot file with result check limits configuration
            2. Setup HbA1C test with patient details
            3. Run test sequence with out-of-range signals
            4. Verify error detection and handling
            5. Validate test completion status

        Expected Results:
            - System should detect signals out of threshold range
            - Appropriate error message should be displayed
            - Test should be aborted
            - Test should be marked as invalid
        """

        assert self.overwrite_and_program_new_lot_file(lct_file_path=HBA1C_RESULT_CHECK_LIMITS_FILE_1), 'Error programming new tag.'

        self.logging.info(
            '*** Test Start: HbA1c simulated smoke test - Result Check out of range.')

        self.HbA1c_setup_with_patient_details(sample='Capillary', ohct_filter=WHOLE_BLOOD_FILTER)

        verdict = self.run_HbA1c_sequence_signal_out_of_threshold_range()

        self.sleep(ANIM_MIN_WAIT)

        self.clear_error_and_complete_to_end()

        assert verdict, 'FAIL: ERROR_THRESH_CHECK_FAILED was not detected or the outcome is incorrect.'

        assert self.is_last_test_invalid(), "FAIL: Expected invalid test result after Result Check out of range."

        self.logging.info(
            '*** Test Complete: HbA1c simulated smoke test - Result Check out of range.')



