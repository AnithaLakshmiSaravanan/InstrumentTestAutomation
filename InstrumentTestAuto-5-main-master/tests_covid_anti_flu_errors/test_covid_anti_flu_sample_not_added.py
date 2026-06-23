"""

Test for Covid Antigen/Flu assay - Using Nasal sample type.

Test to show that the patient test will be aborted if no sample is added to the test strip.

"""

from __future__ import absolute_import
from framework.assay_general.constants import SAMPLE_ADDED_TIMEOUT
from framework.immuno.base_test_covid_antigen_flu import BaseTestCovidAntiFlu


class TestCovidAntiFluNasalSampleNotAdded(BaseTestCovidAntiFlu):


    def test_covid_anti_flu_sample_not_added(self):
        """
              The test ensures that the instrument correctly throws an error and times out if no sample is added within 240
              seconds.
              """

        self.logging.info(
            '*** Test Start: Covid antigen/flu simulated system test - Sample not added.')

        self.covid_antigen_flu_setup_with_patient_user_setup()

        self.self_check_before_covid_antigen_flu()

        time_difference = self.get_response_time_for_sample_not_added()

        self.logging.info('Timeout is: {}'.format(time_difference))

        is_on_timeout = False

        if SAMPLE_ADDED_TIMEOUT - 1 <= float(time_difference) < SAMPLE_ADDED_TIMEOUT + 1:
            is_on_timeout = True

        self.clear_error_no_sample()

        self.complete_to_end(wait_for_test_screen=False, finish_from_test_result=False, open_the_door=False)

        assert is_on_timeout, 'ERROR: Modal Error 016 not triggered or timeout incorrect.'

        self.logging.info(
            '*** Test Complete: Covid antigen/flu simulated system test - Nasal.')
