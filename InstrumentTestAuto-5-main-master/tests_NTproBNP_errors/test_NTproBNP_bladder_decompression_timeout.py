"""
Test for NT-proBNP assay bladder decompression timeout.

This test verifies that the instrument aborts the test and displays an error
when bladder decompression is not complete within 30 seconds.

Reference: S-RD-DOUT-00713 NT-proBNP Assay Procedure Specification
"""

from __future__ import absolute_import
import time

from framework.assay_general.constants import ANIM_MIN_WAIT
from framework.immuno.base_test_NTproBNP import BaseTestNTproBNP

FLUID_DECOMPRESSION_TIMEOUT_MIN_IN_SECONDS = 30.0
FLUID_DECOMPRESSION_TIMEOUT_MAX_IN_SECONDS = 31.5


class TestNTproBNPBladderDecompressionNotDetected(BaseTestNTproBNP):

    def NTproBNP_setup_no_bladder_decompression(self, log_event_string):
        """
        Set up NT-proBNP test without bladder decompression.

        Simulates the NT-proBNP process to the point of bladder decompression,
        ensuring the system times out and throws an error if decompression is
        not detected within the specified time.

        Args:
            log_event_string (str): Log event string to simulate strip movements.

        Returns:
            bool: True if timeout is correctly detected, False otherwise.
        """
        self.NTproBNP_setup_with_patient_user_setup(log_in=True,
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

        self.wait_for_serial_output("Fluid Monitor is in ERROR State",
                                    timeout=60,
                                    test_step=False)

        time_2 = time.time()

        time_difference = float(time_2) - float(time_1)

        time_difference = round(time_difference)

        self.logging.info('Timeout is: {}'.format(time_difference))

        is_on_timeout = False

        if (FLUID_DECOMPRESSION_TIMEOUT_MIN_IN_SECONDS <= float(time_difference) <
                FLUID_DECOMPRESSION_TIMEOUT_MAX_IN_SECONDS):
            is_on_timeout = True

        return is_on_timeout

    def test_NTproBNP_bladder_decompression_not_complete_all_channels(self):
        """
        Validate behavior when bladder decompression is not complete within 30 seconds.

        This test simulates the NT-proBNP process, ensuring the instrument throws
        an error and times out if bladder decompression is not detected within
        the specified time for all channels.

        Raises:
            AssertionError: If the error is not detected or the timeout is incorrect.
        """
        self.logging.info(
            '*** Test Start: NT-proBNP simulated smoke test - bladder decompression not complete for channel 1.')

        verdict = self.NTproBNP_setup_no_bladder_decompression('PV 15 0 55;', )

        self.sleep(ANIM_MIN_WAIT)

        self.clear_test_operational_error()

        self.complete_to_end(wait_for_test_screen=False, finish_from_test_result=False, open_the_door=False)

        assert verdict, 'FAIL: Error not detected or timeout is incorrect'

        self.logging.info(
            '*** Test Complete: NT-proBNP simulated smoke tests - bladder decompression not complete for channel 1.')
