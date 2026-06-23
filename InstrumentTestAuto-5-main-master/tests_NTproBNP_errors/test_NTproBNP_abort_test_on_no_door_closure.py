"""
Test for NT-proBNP assay handling when the door is not closed.

This test verifies that the instrument correctly handles the scenario where
the door is not closed within 13 seconds after the Door Close screen is displayed.

Reference: S-RD-DOUT-00713 NT-proBNP Assay Procedure Specification
"""
from __future__ import absolute_import
from framework.immuno.base_test_NTproBNP import BaseTestNTproBNP


class TestNTproBNPAbortOnDoorClose(BaseTestNTproBNP):

    def test_NTproBNP_skipping_door_close(self):
        """
        Validate instrument behavior when the door is not closed within 13 seconds.

        This test simulates the NT-proBNP process up to the point where the
        instrument waits for the door to close, ensuring an error is thrown
        and the process times out correctly.

        Raises:
            AssertionError: If the error is not detected or the timeout is incorrect,
                            or if the test result is not marked as invalid.
        """

        self.logging.info(
            '*** Test Start: NT-proBNP simulated smoke test - door not closed.')

        verdict = self.NTproBNP_setup_with_patient_details(skip_door_close=True)

        self._close_the_door()

        self.clear_error_and_complete_to_end()

        assert verdict, 'FAIL: Error not detected or timeout is incorrect'

        assert self.is_last_test_invalid(), "Expected invalid test result"

        self.logging.info('*** Test Complete: NT-proBNP simulated smoke test - door not closed.')
