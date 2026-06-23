"""
This test verifies that the instrument throws an error and aborts the test
if the door is not closed within 13 seconds after being prompted.
"""

from __future__ import absolute_import
from framework.immuno.base_test_covid_antigen_pooled import BaseTestCovidAntiPooled


class TestCovidAntiPooledAbortOnDoorClose(BaseTestCovidAntiPooled):

    def test_Covid_Anti_pooled_skipping_door_close(self):
        """
         Covid pooled antigen simulated system test for verifying door-close timeout error handling.

        This test steps through the process of Covid pooled antigen assay using a nasal sample.
        It specifically checks that the system throws an error if the door is not closed
        within 13 seconds of being prompted, and then aborts the test.

        Test Steps:
            - Prepare the UUT (Unit Under Test) for a nasal sample measurement.
            - Simulate the application of a nasal sample.
            - Skip the door-close step and allow the system to trigger a timeout.
            - Verify that the system raises an error after 13 seconds and aborts the test.

        """

        self.logging.info(
            '*** Test Start: Covid antigen pooled simulated system test - Door not closed.')

        verdict = self.covid_pooled_antigen_setup_with_patient_details_no_fluid_move(num_of_patients_to_add=2,
                                                                                     skip_door_close=True)
        self._close_the_door()

        self.clear_error_and_complete_to_end()

        assert verdict, 'ERROR: Error not detected or timeout is incorrect'

        assert self.is_last_test_invalid(), "Expected invalid test result"

        self.logging.info(
            '*** Test Complete: Covid antigen pooled simulated system test - Door not closed.')
