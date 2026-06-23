"""
Bladder Decompression timeout test for Covid Ag & Flu A/B assays.

This test verifies that the instrument aborts the test and
displays an error when bladder decompression is not complete
within 16.7 seconds for channels 1 and 3.

"""

from __future__ import absolute_import
import time

from framework.assay_general.constants import ANIM_MIN_WAIT
from framework.immuno.base_test_covid_antigen_flu import BaseTestCovidAntiFlu
from framework.immuno.immuno_constants import FMOV_CHANNEL_1_COMMAND_FAILED, FMOV_CHANNEL_3_COMMAND_FAILED

TIMEOUT_TOLERANCE_SECONDS = 1.0

FLUID_DECOMPRESSION_TIMEOUT_IN_SECONDS = 16.7
FLUID_DECOMPRESSION_TIMEOUT_MAX_IN_SECONDS = FLUID_DECOMPRESSION_TIMEOUT_IN_SECONDS + TIMEOUT_TOLERANCE_SECONDS


class TestCovidAntiFluBladderDecompressionNotDetected(BaseTestCovidAntiFlu):


    def teardown(self):
        """Always run at the end of each test"""
        self.teardown_class(format_sd=False)

    def covid_anti_flu_setup_no_bladder_decompression(self, log_event_string):

        self.covid_antigen_flu_setup_with_patient_user_setup(log_in=True,
                                                             home_screen=True,
                                                             scan_lot_file=True,
                                                             sample='Nasal')

        self.simulate_strip_movements_until_log_event(log_event_string, 60, test_step=True)

        self.wait_for_serial_output('RSP:{TYPE:FLIFTUP',
                                    timeout=90,
                                    test_step=True)

        time_1 = time.time()

        error_lst = [FMOV_CHANNEL_1_COMMAND_FAILED, FMOV_CHANNEL_3_COMMAND_FAILED]

        output = self.wait_for_serial_output("Fluid Monitor is in ERROR State",
                                             timeout=60,
                                             test_step=False)
        time_2 = time.time()

        for value in error_lst:
            assert value in output, "ERROR: Expected message not in output {}".format(value)

        time_difference = float(time_2) - float(time_1)

        time_difference = round(time_difference)

        self.logging.info('Timeout is: {}'.format(time_difference))

        is_on_timeout = False

        if float(time_difference) < FLUID_DECOMPRESSION_TIMEOUT_MAX_IN_SECONDS:
            is_on_timeout = True

        return is_on_timeout

    def test_covid_anti_flu_bladder_decompression_not_complete(self):
        """
            Covid Ag & Flu A/B simulated test to verify error handling for incomplete bladder decompression.

            This test steps through the Covid Ag & Flu A/B process and checks whether
            the instrument times out and throws an error when bladder decompression is
            not detected within the required 16.7 seconds for channels 1 and 3.

            """

        self.logging.info(
            '*** Test Start: Covid antigen/flu simulated test -'
            'Bladder decompression not complete for channels 1 and 3.')

        verdict = self.covid_anti_flu_setup_no_bladder_decompression('PV 5 0 55;')

        self.sleep(ANIM_MIN_WAIT)

        self.clear_test_operational_error()

        self.complete_to_end(wait_for_test_screen=False, finish_from_test_result=False, open_the_door=False)

        assert verdict, 'ERROR: Error not detected or timeout is incorrect'

        self.logging.info(
            '*** Test Complete: Covid antigen/flu simulated test -'
            ' bladder decompression not complete for channels 1 and 3')
