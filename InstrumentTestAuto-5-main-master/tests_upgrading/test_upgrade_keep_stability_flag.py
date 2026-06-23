"""

Test to verify the OHCT stability flag does not impact SW update, nor is impacted by it

"""
from __future__ import absolute_import
import os

from framework.test.base_constants import OK_STATUS
from tests_upgrading.BaseTestUpgrade import BaseTestUpgrade


class TestUpgradingWithOhctFlag(BaseTestUpgrade):

    def teardown(self):
        self.set_ohct_stable()

    def set_ohct_unstable(self):
        return self.wait_for_serial_output(OK_STATUS, wrapped_command="DEV OHCT_STABILITY 0", test_step=True)

    def set_ohct_stable(self):
        return self.wait_for_serial_output(OK_STATUS, wrapped_command="DEV OHCT_STABILITY 1", test_step=True)

    def get_ohct_stability(self):
        return self.wait_for_serial_output(OK_STATUS, wrapped_command="DEV OHCT_STABILITY", test_step=True)

    def test_upgrade_with_ohct_flag(self):
        self.logging.info('*** Test Start: System upgrade with OHCT flag')

        # Uses same jenkins env vars to decide what to upgrade from/to as normal upgrade job,
        # but should be run from 1.30 to 1.30 as per POC-19257
        # Instructions for running are in:
        # V5P2-SSYSVRF-16542

        baseline_tag = os.environ['BASELINE_TAG']
        baseline_version = self.attempt_sw_upgrade(baseline_tag)
        self.logging.info('Starting SW version: {}'.format(baseline_version))

        self.logging.info("Setting OHCT as unstable")
        self.set_ohct_unstable()

        new_release_tag = os.environ['NEW_RELEASE_TAG']
        new_release_version = self.attempt_sw_upgrade(new_release_tag)
        self.logging.info('Ending SW version: {}'.format(new_release_version))

        stability = self.get_ohct_stability()
        assert "UNSTABLE" in stability, "Expected OHCT unstable flag to remain after upgrade"

        self.logging.info('*** Test Complete: System upgrade with OHCT flag')
