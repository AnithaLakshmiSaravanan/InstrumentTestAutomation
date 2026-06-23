"""
Test for NT-proBNP assay - sample not added error.

This test verifies that an error is detected if the sample is not added to the
test strip within the specified timeout period.

Reference: S-RD-DOUT-00713 NT-proBNP Assay Procedure Specification
"""

from __future__ import absolute_import
from framework.assay_general.constants import SAMPLE_ADDED_TIMEOUT
from framework.immuno.base_test_NTproBNP import BaseTestNTproBNP


class TestNTproBNPSampleNotAdded(BaseTestNTproBNP):

    def test_NTproBNP_sample_not_added(self):
        """
        Validate behavior when the sample is not added within the timeout period.

        This test simulates the NT-proBNP process, ensuring the instrument throws
        an error and times out if the sample is not added to the test strip within
        the specified time.

        Raises:
            AssertionError: If the error is not detected or the timeout is incorrect.
        """

        self.logging.info(
            '*** Test Start: NT-proBNP simulated system test - Sample not added.')

        self.NTproBNP_setup_with_patient_user_setup()

        self.self_check_before_NTproBNP()

        time_difference = self.get_response_time_for_sample_not_added()

        self.logging.info('Timeout is: {}'.format(time_difference))

        is_on_timeout = False

        if float(time_difference) > SAMPLE_ADDED_TIMEOUT + 1:
            is_on_timeout = True

        self.clear_error_no_sample()

        self.complete_to_end(wait_for_test_screen=False,
                             finish_from_test_result=False,
                             open_the_door=False)

        assert is_on_timeout, 'FAIL: Modal Error 016 not triggered or timeout incorrect.'

        self.logging.info(
            '*** Test Complete: NT-proBNP simulated system test.')
