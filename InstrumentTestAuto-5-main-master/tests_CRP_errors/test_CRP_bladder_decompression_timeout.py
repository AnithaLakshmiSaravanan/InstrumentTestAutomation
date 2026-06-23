'''Test for CRP assay - Bladder Decompression Timeout.

This test verifies that the CRP assay process correctly handles the situation when bladder decompression
is not completed within the specified time frame. It ensures that the system behaves as expected and
displays the appropriate error message.

Key Features:
- Validates the timeout behavior for bladder decompression.
- Checks that the expected error is thrown when decompression is incomplete.
'''

from __future__ import absolute_import
import time

from framework.assay_general.constants import ANIM_MIN_WAIT
from framework.immuno.base_test_crp import BaseTestCRP
from framework.immuno.immuno_constants import (FMOV_BLADDER_TWO_TARGET_ONE,
                                               FMOV_BLADDER_FOUR_TARGET_ONE, FMOV_BLADDER_EIGHT_TARGET_ONE,
                                               FMOV_BLADDER_ONE_TARGET_ONE, FMOV_CHANNEL_1_COMMAND_FAILED,
                                               FMOV_CHANNEL_2_COMMAND_FAILED, FMOV_CHANNEL_3_COMMAND_FAILED,
                                               FMOV_CHANNEL_4_COMMAND_FAILED)

FLUID_DECOMPRESSION_TIMEOUT_MIN_IN_SECONDS = 30.0
FLUID_DECOMPRESSION_TIMEOUT_MAX_IN_SECONDS = 31.5


class TestCRPBladderDecompressionNotDetected(BaseTestCRP):

    @classmethod
    def setup_class(cls):
        """Initialize test class setup."""
        pass  # Performed as part of "test setup"

    @classmethod
    def teardown_class(cls, format_sd=True):
        """Clean up test class resources."""
        pass  # Performed as part of "test teardown"

    def setup(self):
        """Initialize test method setup."""
        super(TestCRPBladderDecompressionNotDetected, self).setup_class()
        super(TestCRPBladderDecompressionNotDetected, self).setup()

    def teardown(self):
        """Clean up test method resources."""
        super(TestCRPBladderDecompressionNotDetected, self).teardown_class(format_sd=False)

    def crp_setup_no_bladder_decompression(self, log_event_string, wait_for_error_message):
        """Setup and execute CRP test with bladder decompression timeout.

        Args:
            log_event_string: The event string to log during strip movements
            wait_for_error_message: The error message to wait for

        Returns:
            bool: True if timeout occurred within expected range, False otherwise
        """
        self.crp_setup_with_patient_user_setup(log_in=True,
                                               home_screen=True,
                                               scan_lot_file=True,
                                               sample='Plasma')

        self._wait_for_heating_complete()

        self.simulate_strip_movements_until_log_event(log_event_string,
                                                      60, test_step=True)

        self.wait_for_serial_output(
            'RSP:{TYPE:FLIFTUP',
            timeout=90,
            test_step=True)

        time_1 = time.time()

        self.wait_for_serial_output(
            wait_for_error_message,
            timeout=60,
            test_step=False,
        )

        time_2 = time.time()

        time_difference = float(time_2) - float(time_1)
        time_difference = round(time_difference)

        self.logging.info(f'Timeout is: {time_difference}')

        is_on_timeout = False

        if (FLUID_DECOMPRESSION_TIMEOUT_MIN_IN_SECONDS <= float(time_difference) <
                FLUID_DECOMPRESSION_TIMEOUT_MAX_IN_SECONDS):
            is_on_timeout = True

        return is_on_timeout

    def test_CRP_bladder_decompression_not_complete_channel_1(self):
        """Verify CRP assay behavior when bladder decompression times out on channel 1.

        This test verifies that the instrument throws an error when bladder decompression for channel 1
        is not completed within the specified timeout period. It checks that the expected error message
        is displayed and that the timeout behavior is triggered.

        Steps:
            1. Setup the CRP test with patient details.
            2. Simulate the scenario where bladder decompression is not completed in time.
            3. Validate that the appropriate error is thrown.
            4. Check that the test result indicates a timeout.

        Expected Results:
            - System should detect the bladder decompression timeout
            - Appropriate error should be thrown for channel 1
            - Test should complete with error handling
        """
        self.logging.info('*** Test Start: CRP simulated system test - bladder decompression not complete for channel 1.')

        verdict = self.crp_setup_no_bladder_decompression(FMOV_BLADDER_ONE_TARGET_ONE, FMOV_CHANNEL_1_COMMAND_FAILED)

        self.sleep(ANIM_MIN_WAIT)

        self.clear_test_operational_error()

        self.complete_to_end(wait_for_test_screen=False, finish_from_test_result=False, open_the_door=False)

        assert verdict, 'ERROR: Error not detected or timeout is incorrect'

        self.logging.info('*** Test Complete: CRP simulated system tests - bladder decompression not complete for channel 1.')

    def test_CRP_bladder_decompression_not_complete_channel_2(self):
        """Verify CRP assay behavior when bladder decompression times out on channel 2.

        This test verifies that the instrument throws an error when bladder decompression for channel 2
        is not completed within the specified timeout period. It checks that the expected error message
        is displayed and that the timeout behavior is triggered.

        Steps:
            1. Setup the CRP test with patient details.
            2. Simulate the scenario where bladder decompression is not completed in time.
            3. Validate that the appropriate error is thrown.
            4. Check that the test result indicates a timeout.

        Expected Results:
            - System should detect the bladder decompression timeout
            - Appropriate error should be thrown for channel 2
            - Test should complete with error handling
        """
        self.logging.info('*** Test Start: CRP simulated system test - bladder decompression not complete for channel 2.')

        verdict = self.crp_setup_no_bladder_decompression(FMOV_BLADDER_TWO_TARGET_ONE, FMOV_CHANNEL_2_COMMAND_FAILED)

        self.sleep(ANIM_MIN_WAIT)

        self.clear_test_operational_error()

        self.complete_to_end(wait_for_test_screen=False, finish_from_test_result=False, open_the_door=False)

        assert verdict, 'ERROR: Error not detected or timeout is incorrect'

        self.logging.info('*** Test Complete: CRP simulated system tests - bladder decompression not complete for channel 2.')

    def test_CRP_bladder_decompression_not_complete_channel_3(self):
        """Verify CRP assay behavior when bladder decompression times out on channel 3.

        This test verifies that the instrument throws an error when bladder decompression for channel 3
        is not completed within the specified timeout period. It checks that the expected error message
        is displayed and that the timeout behavior is triggered.

        Steps:
            1. Setup the CRP test with patient details.
            2. Simulate the scenario where bladder decompression is not completed in time.
            3. Validate that the appropriate error is thrown.
            4. Check that the test result indicates a timeout.

        Expected Results:
            - System should detect the bladder decompression timeout
            - Appropriate error should be thrown for channel 3
            - Test should complete with error handling
        """
        self.logging.info('*** Test Start: CRP simulated system test - bladder decompression not complete for channel 3.')

        verdict = self.crp_setup_no_bladder_decompression(FMOV_BLADDER_FOUR_TARGET_ONE, FMOV_CHANNEL_3_COMMAND_FAILED)

        self.sleep(ANIM_MIN_WAIT)

        self.clear_test_operational_error()

        self.complete_to_end(wait_for_test_screen=False, finish_from_test_result=False, open_the_door=False)

        assert verdict, 'ERROR: Error not detected or timeout is incorrect'

        self.logging.info('*** Test Complete: CRP simulated system tests - bladder decompression not complete for channel 3.')

    def test_CRP_bladder_decompression_not_complete_channel_4(self):
        """Verify CRP assay behavior when bladder decompression times out on channel 4.

        This test verifies that the instrument throws an error when bladder decompression for channel 4
        is not completed within the specified timeout period. It checks that the expected error message
        is displayed and that the timeout behavior is triggered.

        Steps:
            1. Setup the CRP test with patient details.
            2. Simulate the scenario where bladder decompression is not completed in time.
            3. Validate that the appropriate error is thrown.
            4. Check that the test result indicates a timeout.

        Expected Results:
            - System should detect the bladder decompression timeout
            - Appropriate error should be thrown for channel 4
            - Test should complete with error handling
        """
        self.logging.info('*** Test Start: CRP simulated system test - bladder decompression not complete for channel 4.')

        verdict = self.crp_setup_no_bladder_decompression(FMOV_BLADDER_EIGHT_TARGET_ONE, FMOV_CHANNEL_4_COMMAND_FAILED)

        self.sleep(ANIM_MIN_WAIT)

        self.clear_test_operational_error()

        self.complete_to_end(wait_for_test_screen=False, finish_from_test_result=False, open_the_door=False)

        assert verdict, 'ERROR: Error not detected or timeout is incorrect'

        self.logging.info('*** Test Complete: CRP simulated system tests - bladder decompression not complete for channel 4.')

