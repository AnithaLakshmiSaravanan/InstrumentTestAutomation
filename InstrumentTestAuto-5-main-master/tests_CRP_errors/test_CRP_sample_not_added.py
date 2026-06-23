'''Test for CRP assay - Sample Not Added Timeout.

This test verifies that the instrument correctly handles cases where no sample
is added to the test strip within the specified timeout period.

Key Features:
- Validates sample addition timeout behavior
- Verifies error detection and test abortion
- Ensures proper error message display
- Tests timeout period accuracy
'''

from __future__ import absolute_import
from framework.assay_general.constants import SAMPLE_ADDED_TIMEOUT
from framework.immuno.base_test_crp import BaseTestCRP


class TestCRPSampleNotAdded(BaseTestCRP):

    def test_crp_sample_not_added(self):
        """Verify CRP assay behavior when no sample is added.

        This test verifies that the instrument correctly handles cases where
        no sample is added to the test strip within the specified timeout period.

        Steps:
            1. Setup CRP test with patient details
            2. Perform self-check
            3. Wait for sample addition timeout
            4. Verify error detection and handling
            5. Validate timeout period accuracy

        Expected Results:
            - System should detect sample not added condition
            - Appropriate error message should be displayed
            - Test should be aborted
            - Timeout should occur within expected period
        """
        self.logging.info('*** Test Start: CRP simulated system test - Sample not added.')

        self.crp_setup_with_patient_user_setup()

        self.self_check_before_crp()

        time_difference = self.get_response_time_for_sample_not_added()

        self.logging.info(f'Timeout is: {time_difference}')

        is_on_timeout = False

        if float(time_difference) > SAMPLE_ADDED_TIMEOUT + 1:
            is_on_timeout = True

        self.clear_error_no_sample()

        self.complete_to_end(wait_for_test_screen=False,
                             finish_from_test_result=False,
                             open_the_door=False)

        assert is_on_timeout, 'ERROR: Modal Error 016 not triggered or timeout incorrect.'

        self.logging.info('*** Test Complete: CRP simulated system test.')
