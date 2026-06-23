"""
This script is a test for the Covid Pooled Antigen assay, simulating the scenario where the user fails to add a
sample within a specified timeout period.
"""

from __future__ import absolute_import
from framework.assay_general.constants import SAMPLE_ADDED_TIMEOUT
from framework.immuno.base_test_covid_antigen_pooled import BaseTestCovidAntiPooled


class TestCovidAntiPooledNasalSampleNotAdded(BaseTestCovidAntiPooled):

    def test_Covid_Anti_pooled_sample_not_added(self):
        """
        The test ensures that the instrument correctly throws an error and times out if no sample is added within 240
        seconds.
        """

        self.logging.info(
            '*** Test Start: Covid antigen pooled simulated system test - Sample not added.')

        self.covid_pooled_antigen_setup_with_patient_user_setup(num_of_patients_to_add=2)

        self.self_check_before_covid_antigen()

        time_difference = self.get_response_time_for_sample_not_added()

        self.logging.info('Timeout is: {}'.format(time_difference))

        is_on_timeout = False

        if SAMPLE_ADDED_TIMEOUT - 1 <= float(time_difference) < SAMPLE_ADDED_TIMEOUT + 1:
            is_on_timeout = True

        assert is_on_timeout, 'ERROR: Modal Error 016 not triggered or timeout incorrect.'

        self.clear_error_no_sample()

        self.complete_to_end(wait_for_test_screen=False, finish_from_test_result=False, open_the_door=False)

        self.logging.info(
            '*** Test Complete: Covid antigen pooled simulated system test - Sample not added.')
