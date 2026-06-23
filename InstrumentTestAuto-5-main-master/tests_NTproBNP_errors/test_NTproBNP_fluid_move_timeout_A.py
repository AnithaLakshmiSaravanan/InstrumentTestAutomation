"""
Test for NT-proBNP assay fluid movement timeout at Zone A.

This test verifies that the instrument displays an error when fluid in channels
is not detected at Zone A within 120 seconds.

Reference: S-RD-DOUT-00713 NT-proBNP Assay Procedure Specification

"""

from __future__ import absolute_import
from framework.assay_general.constants import ANIM_MIN_WAIT
from framework.immuno.base_test_NTproBNP import BaseTestNTproBNP
from framework.immuno.immuno_constants import FMOV_ALL_BLADDERS_TARGET_TWO
from framework.page_objects.errors import ok_button_error038

FLUID_MOVE_TIMEOUT_IN_SECONDS = 120.0
FLUID_MOVE_TIMEOUT_MAX_IN_SECONDS = FLUID_MOVE_TIMEOUT_IN_SECONDS + 0.5


class TestNTproBNPFluidNotDetectedZoneA(BaseTestNTproBNP):

    def NTproBNP_setup_no_fluid_move_zone_A(self):
        """
        Set up NT-proBNP test without fluid movement to Zone A.

        Simulates the NT-proBNP process to the point of fluid movement to Zone A,
        ensuring the system times out and throws an error if fluid is not detected
        within the specified time.

        Returns:
            bool: True if timeout is correctly detected, False otherwise.
        """
        self.NTproBNP_setup_with_patient_details_no_fluid_move()

        time_difference = self.get_response_time_for_fluid_error_message_038(FMOV_ALL_BLADDERS_TARGET_TWO)

        self.logging.info('Timeout is: {}'.format(time_difference))

        is_on_timeout = False

        if float(time_difference) < FLUID_MOVE_TIMEOUT_MAX_IN_SECONDS:
            is_on_timeout = True

        return is_on_timeout

    def test_NTproBNP_fluid_not_seen_in_channel_zone_A(self):
        """
        Validate behavior when fluid is not detected at Zone A within 120 seconds.

        This test simulates the NT-proBNP process, ensuring the instrument throws
        an error and times out if fluid is not detected at Zone A within the specified time.

        Raises:
            AssertionError: If the error is not detected, the timeout is incorrect,
                            or the test result is not marked as invalid.
        """
        self.logging.info(
            '*** Test Start: NT-proBNP simulated test - fluid does not reach Zone A before timeout.')

        verdict = self.NTproBNP_setup_no_fluid_move_zone_A()

        self.sleep(ANIM_MIN_WAIT)

        self.clear_error_and_complete_to_end(specific_error_button=ok_button_error038)

        assert verdict, 'FAIL: Error not detected or timeout is incorrect'

        assert self.is_last_test_invalid(), "Expected invalid test result"

        self.logging.info(
            '*** Test Complete: NT-proBNP simulated tests - fluid does not reach Zone A before timeout.')
