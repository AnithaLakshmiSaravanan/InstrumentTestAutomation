"""
This test verifies that the instrument correctly detects and handles a dry check error
for Zone B during the SARS-CoV-2 & RSV assay process. The test ensures that the instrument
checks the voltage status of the target fill-detect electrodes before initiating bladder
actuator movement. If any target electrode is not dry, the test is aborted, and an error
is indicated.
"""

from __future__ import absolute_import
from framework.assay_general.constants import ANIM_MIN_WAIT
from framework.immuno.base_test_covid_antigen_rsv import BaseTestCovidAntiRSV
from framework.immuno.immuno_constants import (ERROR_FLUID_DRY_CHECK_FAILED, SPSC_COMMAND_ACCEPTED,
                                               ERROR, ERROR_THRESH_CHECK_FAILED,
                                               FLUID_POSITION_3, QOS_OK_MESSAGE, RESULT_CHECK_OK_MESSAGE)


class TestCovidAntiRSVFluidDryCheckErrorZoneB(BaseTestCovidAntiRSV):

    def covid_antigen_rsv_setup_trigger_dry_check_error_zone_B(self):
        self.covid_antigen_rsv_setup_with_patient_details_no_fluid_move()

        self._simulate_fluid_mov_in_all_channels_to_target_a()

        self.wait_for_serial_output(SPSC_COMMAND_ACCEPTED,
                                    timeout=120,
                                    error_condition=ERROR,
                                    test_step=True)

        self._turn_on_covid_sample_leds()

        self.wait_for_serial_output(QOS_OK_MESSAGE,
                                    test_step=True,
                                    timeout=60)

        self.wait_for_serial_output(RESULT_CHECK_OK_MESSAGE,
                                    test_step=True,
                                    timeout=60,
                                    error_condition=ERROR_THRESH_CHECK_FAILED)

        self.wait_for_serial_output('RSP:{TYPE:FDM',
                                    timeout=60,
                                    test_step=True)

        self._move_fluid_in_all_channels_to_position(FLUID_POSITION_3)

        result = self.wait_for_serial_output(ERROR_FLUID_DRY_CHECK_FAILED,
                                             timeout=30,
                                             test_step=False)

        return result

    def test_covid_antigen_rsv_dry_check_error_in_channel_zone_B(self):
        """
            Steps:
                    - Simulate the SARS-CoV-2 & RSV assay process with fluid movement to Zone B.
                    - Trigger a dry check error due to premature fluid movement.
                    - Verify that the instrument throws the expected error and aborts the test.

           This test requires:
                    - An instrumented device and strip.
                    - A strip with a scanned image for edge detection and a barcode for reading.
                    - Control over strip sample detection and fluid detection points via the Pi breakout.

           Expected Behavior:
                    - The instrument performs a dry check on Zone B before fluid movement.
                    - If the dry check fails, the instrument raises an error and aborts the test.

           """

        self.logging.info('*** Test Start: Covid Antigen/RSV simulated smoke test - Dry Check Error at Zone B.')

        verdict = self.covid_antigen_rsv_setup_trigger_dry_check_error_zone_B()

        self.sleep(ANIM_MIN_WAIT)

        self.clear_error_and_complete_to_end()

        assert verdict, 'ERROR: Error not detected.'

        assert self.is_last_test_invalid(), "Expected invalid test result"

        self.logging.info('*** Test Complete: Covid Antigen/RSV simulated smoke test - Dry Check Error at Zone B.')
