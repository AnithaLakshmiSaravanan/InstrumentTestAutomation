"""
Test for DDimer assay handling when the door is not closed.

This test verifies that the instrument correctly handles the scenario where
the door is not closed within 13 seconds after the Door Close screen is displayed.

Ref: S-RD-DOUT-00141 D-dimer Assay Proc Spec.

"""

from __future__ import absolute_import
from framework.immuno.base_test_ddimer import BaseTestDDimer


class TestDdimerAbortOnDoorClose(BaseTestDDimer):

    def test_DDIMER_skipping_door_close(self):
        """
               Validate instrument behavior when the door is not closed within 13 seconds.

               This test simulates the DDimer process up to the point where the
               instrument waits for the door to close, ensuring an error is thrown
               and the process times out correctly.

               Raises:
                   AssertionError: If the error is not detected or the timeout is incorrect,
                                   or if the test result is not marked as invalid.
               """

        self.logging.info(
            '*** Test Start: D-Dimer simulated system test - door not closed.')

        verdict = self.ddimer_setup_with_patient_details(skip_door_close=True)

        self.logging.info(f'Verdict: {verdict}')

        self._close_the_door()

        self.clear_error_and_complete_to_end()

        assert verdict, 'FAIL: Error not detected or timeout is incorrect'

        assert self.is_last_test_invalid(), "FAIL: Expected invalid test result"

        self.logging.info('*** Test Complete: D-Dimer simulated system tests - door not closed.')



