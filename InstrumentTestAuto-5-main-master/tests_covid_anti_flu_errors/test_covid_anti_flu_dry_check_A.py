"""

This test verifies that the instrument shall check the status of the target
fill detect electrodes before initiating bladder actuator movement, abort
the test and indicate an error if the voltage indicates that any target electrode is not dry.

This is for Zone A.

Reference: S-RD-DOUT-00355 - SARS-CoV-2 Ag & Flu A/B Assay Processing Specification

"""

from __future__ import absolute_import
from framework.assay_general.constants import ANIM_MIN_WAIT
from framework.immuno.base_test_covid_antigen_flu import BaseTestCovidAntiFlu
from framework.immuno.immuno_constants import (FLUID_POSITION_2, ERROR_FLUID_DRY_CHECK_FAILED, SPSC_COMMAND_ACCEPTED,
                                               THRESH_CHECK_OK_MESSAGE, ERROR, ERROR_THRESH_CHECK_FAILED)


class TestCovidAntiFluFluidDryCheckErrorZoneA(BaseTestCovidAntiFlu):

    def covid_antigen_flu_setup_trigger_dry_check_error_zone_A(self):
        self.covid_antigen_flu_setup_with_patient_details_no_fluid_move()

        self.wait_for_serial_output(SPSC_COMMAND_ACCEPTED,
                                    timeout=240,
                                    error_condition=ERROR,
                                    test_step=True)

        self.wait_for_serial_output(THRESH_CHECK_OK_MESSAGE,
                                    test_step=True,
                                    timeout=60,
                                    error_condition=ERROR_THRESH_CHECK_FAILED)

        self._move_fluid_in_all_channels_to_position(FLUID_POSITION_2)

        result = self.wait_for_serial_output(ERROR_FLUID_DRY_CHECK_FAILED,
                                             timeout=30,
                                             test_step=False, )

        return result

    def test_covid_antigen_flu_dry_check_error_in_channel_zone_A(self):
        """
                    This test simulates a Covid Ag & Flu A/B assays and verifies that
                    the instrument aborts the test and raises an error while triggering fluid movement
                    to Zone A too fast and resulting in dry check error.

                    """

        self.logging.info(
            '*** Test Start: Covid antigen/flu simulated smoke test - Dry Check Error at Zone A.')

        verdict = self.covid_antigen_flu_setup_trigger_dry_check_error_zone_A()

        self.sleep(ANIM_MIN_WAIT)

        self.clear_error_and_complete_to_end()

        assert verdict, 'ERROR: Error not detected.'

        assert self.is_last_test_invalid(), "Expected invalid test result"

        self.logging.info(
            '*** Test Complete: Covid antigen/flu simulated smoke test - Dry Check Error at Zone A.')
