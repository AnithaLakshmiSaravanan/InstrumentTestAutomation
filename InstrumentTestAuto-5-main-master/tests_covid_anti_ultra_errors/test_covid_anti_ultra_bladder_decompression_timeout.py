"""
Bladder Decompression timeout test for Covid Antigen Ultra assay

This test verifies that the instrument aborts the test and
displays an error when bladder decompression is not complete
within 100 seconds.

"""

from __future__ import absolute_import
import time

from framework.assay_general.constants import ANIM_MIN_WAIT, DELAY_INDICATOR
from framework.immuno.base_test_covid_antigen_ultra import BaseTestCovidAntiUltra
from framework.immuno.immuno_constants import FMOV_COMMAND_FAILED

FLUID_DECOMPRESSION_TIMEOUT_IN_SECONDS = 100.0


class TestCovidAntiUltraBladderDecompressionNotDetected(BaseTestCovidAntiUltra):

    def covid_anti_ultra_setup_no_bladder_decompression(self, log_event_string):
        """
        Simulates a setup for Covid Antigen Ultra assay without bladder decompression
        and checks for timeout and error handling.
        """
        self.covid_antigen_ultra_setup_with_patient_user_setup(log_in=True,
                                                               home_screen=True,
                                                               scan_lot_file=True,
                                                               sample='Nasal')

        self.simulate_strip_movements_until_log_event(wait_for_value=DELAY_INDICATOR,
                                                      wait_timeout_secs=90)

        self.simulate_strip_movements_until_log_event(log_event_string,
                                                      60, test_step=True)

        self.wait_for_serial_output(
            'RSP:{TYPE:FLIFTUP',
            timeout=90,
            test_step=True)

        start_time_secs = time.time()

        self.wait_for_serial_output(
            FMOV_COMMAND_FAILED,
            timeout=60,
            test_step=False,
        )

        end_time_secs = time.time()

        time_difference = float(end_time_secs) - float(start_time_secs)

        time_difference = round(time_difference)

        self.logging.info('Timeout is: {}'.format(time_difference))

        is_on_timeout = False

        if float(time_difference) <= FLUID_DECOMPRESSION_TIMEOUT_IN_SECONDS:
            is_on_timeout = True

        return is_on_timeout

    def test_covid_anti_ultra_bladder_decompression_not_complete(self):
        """
        Covid Antigen Ultra simulated test to verify error handling for incomplete bladder decompression.

        This test steps through the Covid Antigen Ultra process and checks whether
        the instrument times out and throws an error when bladder decompression is
        not detected within the required 100 seconds.

        """

        self.logging.info(
            '*** Test Start: Covid Antigen Ultra simulated smoke test - bladder decompression not complete.')

        verdict = self.covid_anti_ultra_setup_no_bladder_decompression('FMOV 15 1 1.5 100;')

        self.sleep(ANIM_MIN_WAIT)

        self.clear_test_operational_error()

        self.complete_to_end(wait_for_test_screen=False, finish_from_test_result=False, open_the_door=False)

        assert verdict, 'FAIL: Error not detected or timeout is incorrect'

        self.logging.info(
            '*** Test Complete: Covid Antigen Ultra simulated smoke tests - '
            'bladder decompression not complete.')
