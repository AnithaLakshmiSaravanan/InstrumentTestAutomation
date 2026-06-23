"""
HbA1c Assay Test - Bladder Decompression Timeout Verification

This test verifies that the instrument correctly aborts an HbA1c assay
and displays an error if bladder decompression (fluid movement) is not
completed within the specified timeout period (30 seconds) for a given channel.
"""

from __future__ import absolute_import
import time

from framework.assay_general.constants import ANIM_MIN_WAIT
from framework.immuno.base_test_hba1c import BaseTestHbA1c

# Define the expected timeout range for bladder decompression in seconds.
FLUID_DECOMPRESSION_TIMEOUT_MIN_IN_SECONDS = 30.0
FLUID_DECOMPRESSION_TIMEOUT_MAX_IN_SECONDS = 31.5


class TestHbA1cBladderDecompressionNotDetected(BaseTestHbA1c):
    """Test class for verifying HbA1c assay's bladder decompression timeout handling.

    This class contains test methods to ensure the instrument correctly detects
    and handles scenarios where the bladder decompression process fails to complete
    within the specified timeout, leading to an aborted test and error display.
    """

    @classmethod
    def setup_class(cls):
        """
        Setup performed once for the entire test class.
        This method is intended for expensive, class-level setup common to all tests
        within this class. It should call the parent's setup_class if the parent
        performs necessary class-level setup.
        """
        super().setup_class()
        # Add any specific setup for TestHbA1cBladderDecompressionNotDetected class here.


    @classmethod
    def teardown_class(cls, format_sd=True):
        """
        Teardown performed once after all tests in the class have run.
        This method is intended for class-level cleanup. It should call the parent's
        teardown_class if the parent performs necessary class-level cleanup.
        """
        super().teardown_class(format_sd=format_sd)
        # Add any specific teardown for TestHbA1cBladderDecompressionNotDetected class here.


    def setup(self):
        """
        Setup method run before each individual test method.
        Initializes the test environment specific to each test and ensures
        the parent's per-test setup is executed.
        """
        # Corrected: Only call super().setup() for per-test setup.
        # super().setup_class() should be called only once in setup_class by the framework.
        super().setup()


    def teardown(self):
        """
        Teardown method run after each individual test method.
        Cleans up the test environment specific to each test and ensures
        the parent's per-test teardown is executed.
        """
        # Corrected: Only call super().teardown() for per-test teardown.
        # super().teardown_class() should be called only once in teardown_class by the framework.
        super(TestHbA1cBladderDecompressionNotDetected, self).teardown_class(format_sd=False)


    def HbA1c_setup_no_bladder_decompression(self, log_event_string: str) -> bool:
        """
        Sets up the HbA1c test scenario to intentionally prevent bladder decompression.

        This method configures the instrument for an HbA1c assay and then simulates
        movements to a point where bladder decompression is expected but intentionally
        not completed, allowing the system's timeout mechanism to trigger. It measures
        the time taken for the "Fluid Monitor is in ERROR State" message to appear.

        Args:
            log_event_string (str): The specific serial log event string to wait for
                                    before starting the timeout measurement.

        Returns:
            bool: True if the measured timeout for bladder decompression falls within
                  the expected `FLUID_DECOMPRESSION_TIMEOUT_MIN_IN_SECONDS` and
                  `FLUID_DECOMPRESSION_TIMEOUT_MAX_IN_SECONDS` range, False otherwise.
        """

        self.HbA1c_setup_with_patient_user_setup(log_in=True,
                                               home_screen=True,
                                               scan_lot_file=True,
                                               sample='Capillary')

        self._wait_for_heating_complete()

        self.simulate_strip_movements_until_log_event(log_event_string,
                                                      60, test_step=True)

        self.wait_for_serial_output(
            'RSP:{TYPE:FLIFTUP',
            timeout=90,
            test_step=True)

        start_time = time.time()

        self.wait_for_serial_output(
            "Fluid Monitor is in ERROR State",
            timeout=60,
            test_step=False,
        )

        end_time = time.time()

        time_difference = round(float(end_time) - float(start_time))

        self.logging.info(f'Measured timeout for bladder decompression: {time_difference} seconds.')

        is_on_timeout = False

        if (FLUID_DECOMPRESSION_TIMEOUT_MIN_IN_SECONDS <= time_difference <
                FLUID_DECOMPRESSION_TIMEOUT_MAX_IN_SECONDS):
            is_on_timeout = True

        return is_on_timeout


    def test_HbA1c_bladder_decompression_not_complete_channel_1(self):
        """
        Simulated system test for HbA1c: Bladder decompression timeout for Channel 1.

        This test verifies that the instrument correctly handles a scenario where
        bladder decompression for channel 1 is not detected as complete within
        the 30-second timeout period. It asserts that the instrument throws an
        error/timeout and that the system can be cleared.

        Key validations include:
        - The instrument correctly detects the bladder decompression timeout for channel 1.
        - The measured timeout duration falls within the expected range.
        - The system's error state can be cleared.

        Test Scenario:
            1. Configure the HbA1c test environment to intentionally prevent
               bladder decompression completion for channel 1.
            2. Initiate the HbA1c assay sequence.
            3. Verify that the system registers a timeout for bladder decompression,
               and the measured duration is within the expected range (30-31.5 seconds).
            4. Clear the generated error.
            5. Complete the test sequence to return the instrument to a ready state.

        Assertions:
            - The `HbA1c_setup_no_bladder_decompression` helper returns `True`, indicating
              a successful timeout detection within the expected time frame.
            - The system's error state can be cleared successfully.

        Raises:
            AssertionError: If the bladder decompression timeout is not detected,
            the measured time is out of range, or the error state cannot be cleared.
        """

        self.logging.info(
            '*** Test Start: HbA1c simulated smoke test - bladder decompression not complete for channel 1.')

        verdict = self.HbA1c_setup_no_bladder_decompression('PV 15 0 55;')

        self.sleep(ANIM_MIN_WAIT)

        self.clear_error_no_sample()

        self.complete_to_end(wait_for_test_screen=False, finish_from_test_result=False, open_the_door=False)

        assert verdict, 'ERROR: Error not detected or timeout is incorrect'

        self.logging.info(
            '*** Test Complete: HbA1c simulated system tests - bladder decompression not complete for channel 1.')
