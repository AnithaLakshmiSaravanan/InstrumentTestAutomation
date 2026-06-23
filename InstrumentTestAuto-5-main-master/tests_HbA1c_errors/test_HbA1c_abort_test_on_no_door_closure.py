"""
Test for HbA1c assay - Handling no door close scenario.

This test verifies that the HbA1c assay process correctly handles the situation when the test chamber door
is not closed within the specified time (13 seconds) after the "Close Door" screen is displayed.
It ensures that the system behaves as expected and triggers the appropriate error or timeout.

Key Features:
- Validates the error handling when the door is not closed within 13 seconds.
- Checks that the expected timeout behavior is triggered and the test is marked invalid.

Doc. ref. S-RD-DOUT-00693
"""

from __future__ import absolute_import
from framework.immuno.base_test_hba1c import BaseTestHbA1c


class TestHbA1cAbortOnDoorClose(BaseTestHbA1c):
    """Test class for verifying HbA1c assay behavior when door is not closed.

    This class contains test methods to verify that the HbA1c assay process correctly
    handles scenarios where the test chamber door is not closed within the 13-second time limit.
    It ensures proper error handling and timeout behavior, leading to an invalid test result.
    """

    def test_HbA1c_skipping_door_close(self):
        """Verify HbA1c assay behavior when door is not closed within 13-second time limit.

        This test verifies that the instrument correctly handles the situation when the test chamber door
        is not closed within 13 seconds after the "Close Door" screen has been displayed. It checks that the
        expected error is triggered, that the system times out appropriately, and that the test result is
        marked as invalid.

        Test Scenario:
            1. Setup the HbA1c test with patient details, configuring it to bypass automatic door close detection.
            2. Allow the system to wait for the door to close, letting the 13-second timeout elapse.
            3. Manually close the door (if necessary to clear the state for `complete_to_end`).
            4. Clear any active errors and proceed to the end of the test sequence.

        Expected Results:
            - The system should detect the door not being closed within 13 seconds.
            - An appropriate error/timeout verdict should be returned by the setup phase.
            - The test should be marked as invalid in the system's records.

        Assertions:
            - The verdict from `HbA1c_setup_with_patient_details(skip_door_close=True)` is `True`, indicating the timeout was correctly detected.
            - The last test recorded by the instrument is marked as invalid.

        Raises:
            AssertionError: If the expected error/timeout is not detected, or if the
                            last test result is not marked as invalid.
        """

        self.logging.info('*** Test Start: HbA1c simulated system test - door not closed.')


        verdict = self.HbA1c_setup_with_patient_details(skip_door_close=True)

        self._close_the_door()

        self.clear_error_and_complete_to_end()

        assert verdict, 'FAIL: Error not detected or timeout is incorrect for door not closed scenario.'

        assert self.is_last_test_invalid(), "FAIL: Expected invalid test result after door not closed timeout."

        self.logging.info('*** Test Complete: HbA1c simulated system test - door not closed.')

