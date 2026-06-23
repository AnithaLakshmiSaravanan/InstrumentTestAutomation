'''Test for CRP assay - Handling no door close scenario.

This test verifies that the CRP assay process correctly handles the situation when the door is not closed
within the specified time after the Door Close screen is displayed. It ensures that the system behaves as expected
and throws the appropriate error.

Key Features:
- Validates the error handling when the door is not closed in time.
- Checks that the expected timeout behavior is triggered.
'''

from __future__ import absolute_import
from framework.immuno.base_test_crp import BaseTestCRP


class TestCRPAbortOnDoorClose(BaseTestCRP):
    """Test class for verifying CRP assay behavior when door is not closed.

    This class contains test methods to verify that the CRP assay process correctly
    handles scenarios where the door is not closed within the specified time limit.
    It ensures proper error handling and timeout behavior.
    """

    def test_CRP_skipping_door_close(self):
        """Verify CRP assay behavior when door is not closed within time limit.

        This test verifies that the instrument correctly handles the situation when the door is not closed
        within the specified time after the Door Close screen has been displayed. It checks that the expected
        error is thrown and that the system times out appropriately.

        Steps:
            1. Setup the CRP test with patient details.
            2. Simulate the scenario where the door is not closed within the time limit.
            3. Validate that the appropriate error is thrown.
            4. Check that the test result indicates a timeout.

        Expected Results:
            - System should detect the door not being closed
            - Appropriate error should be thrown
            - Test should be marked as invalid
        """

        self.logging.info('*** Test Start: CRP simulated system test - door not closed.')

        verdict = self.crp_setup_with_patient_details(skip_door_close=True)

        self._close_the_door()

        self.clear_error_and_complete_to_end()

        assert verdict, 'ERROR: Error not detected or timeout is incorrect'

        assert self.is_last_test_invalid(), "Expected invalid test result"

        self.logging.info('*** Test Complete: CRP simulated system test - door not closed.')

