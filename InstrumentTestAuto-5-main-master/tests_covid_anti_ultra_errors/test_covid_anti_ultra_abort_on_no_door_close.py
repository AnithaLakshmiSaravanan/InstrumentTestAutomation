"""
This test verifies that the instrument throws an error and aborts the test
if the door is not closed within 13 seconds after being prompted.

"""

from __future__ import absolute_import
from framework.immuno.base_test_covid_antigen_ultra import BaseTestCovidAntiUltra


class TestCovidAntiUltraAbortOnDoorClose(BaseTestCovidAntiUltra):

    def test_covid_anti_ultra_skipping_door_close(self):
        """
         Covid antigen ultra simulated system test for verifying door-close timeout error handling.

        This test steps through the process of Covid antigen ultra assay using a nasal sample.
        It specifically checks that the system throws an error if the door is not closed
        within 13 seconds of being prompted, and then aborts the test.

        Test Steps:
            - Prepare the UUT (Unit Under Test) for a nasal sample measurement.
            - Simulate the application of a nasal sample.
            - Skip the door-close step and allow the system to trigger a timeout.
            - Verify that the system raises an error after 13 seconds and aborts the test.

        """

        self.logging.info(
            '*** Test Start: Covid antigen ultra simulated system test - Door not closed.')

        verdict = self.covid_antigen_ultra_setup_with_patient_details(skip_door_close=True)

        self._close_the_door()

        self.clear_error_and_complete_to_end()

        assert verdict, 'FAIL: Error not detected or timeout is incorrect'

        assert self.is_last_test_invalid(), "FAIL: Expected invalid test result"

        self.logging.info(
            '*** Test Complete: Covid antigen ultra simulated system test - Door not closed.')
