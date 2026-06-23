"""

Test to verify the instrument can be downgraded and upgraded with no impact to/from password reset codes

"""
from __future__ import absolute_import
import os

from framework.immuno.base_test_ddimer import ERROR_IMMUNO_PROCESSING
from framework.test.base_constants import VALID_PRAC
from tests_upgrading.BaseTestUpgrade import BaseTestUpgrade

DDIMER_LCF_FILE = 'ddimer_binaries/Master_D-Dimer_1000243_automated_upgrades_file1.bin'


class TestDowngradeUpgradePwdRst(BaseTestUpgrade):

    def test_downgrade_upgrade_pwdrst(self):
        self.logging.info('*** Test Start: Downgrade/Upgrade/Pwd reset')

        # Run with a version before password reset, e.g. 1.29 for baseline and
        # with password reset, e.g. 1.30 as new
        # Instructions for running are in:
        # V5P2-SSYSVRF-16555

        pracs = ["ABC123", "DEF456"]

        new_release_tag = os.environ['NEW_RELEASE_TAG']
        new_release_version = self.attempt_sw_upgrade(new_release_tag)
        self.logging.info('Starting SW version: {}'.format(new_release_version))

        # Do pwd reset
        self.add_prac(pracs[0])

        baseline_tag = os.environ['BASELINE_TAG']
        downgrade_version = self.attempt_sw_upgrade(baseline_tag)
        self.logging.info('Downgraded SW version: {}'.format(downgrade_version))

        # Run a test
        verdict = self.execute_dry_lcf(
            error_condition=ERROR_IMMUNO_PROCESSING,
            lot_file=DDIMER_LCF_FILE,
            assay="D-Dimer",
            sample_type="PLASMA",
            script_timeout=150)
        assert verdict, 'FAIL: DDIMER failed to generate result'

        new_release_version = self.attempt_sw_upgrade(new_release_tag)
        self.logging.info('Ending SW version: {}'.format(new_release_version))

        # Do pwd reset
        self.add_prac(pracs[1])

        self.logging.info("Try PRACs")
        for prac in pracs:
            self.logging.info("Try valid PRAC")
            log = self.do_login(prac, expected_msg=VALID_PRAC)
            assert log, "PRAC not accepted as valid"

            self.logging.info("Cancel pwd reset")
            self.cancel_and_discard()

        self.logging.info('*** Test Complete: Downgrade/Upgrade/Pwd reset')
