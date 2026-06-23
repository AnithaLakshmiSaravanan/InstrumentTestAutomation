"""

Test to verify that corrupted upgrade does not succeed (V5P2-SSYSVRF-6725).
There are two failure mechanisms:

1. Corrupted ULD file will mean upgrade "happens" but will not boot (either ULD file)
2. Corrupted key file will mean upgrade skipped entirely

NB:
20:ERR USB TIMEOUT      means bootloader failed to actually read USB properly so will just boot without trying to upgrade

20:ERR IMAGE CHECK      means ULD file was corrupt, also:
34:ERR IMGCHKC          means ULD file was corrupt
-1: STOP AND RESET      means ULD file was corrupt (last message)
loadKeys keyset load FILE:/syskeys.txt failed
                        means Key file was corrupt, will boot back to previous version

"""
from __future__ import absolute_import
from parameterized import parameterized
from tests_upgrading.BaseTestUpgrade import BaseTestUpgrade

PARAMETERS = [
    ("sysapp.uld", "-1: STOP AND RESET"),
    ("sysimage.uld", "-1: STOP AND RESET"),
    ("syskeys.txt", "loadKeys keyset load FILE:/syskeys.txt failed"),
]



class TestUpgradingCorrupted(BaseTestUpgrade):


    def teardown(self):
        sw_version = self.maybe_get_version()
        if sw_version in self.baseline_tag:
            self.logging.info("Already have baseline version running")
            return
        self.logging.info("Restore good version {}".format(self.baseline_tag))
        baseline_version = self.attempt_sw_upgrade(self.baseline_tag)
        self.logging.info("Version {} restored".format(baseline_version))


    @parameterized.expand(PARAMETERS)
    def test_upgrade_corrupted(self, file_to_corrupt, expected_msg):
        self.log_start('System upgrade with corrupted {} file'.format(file_to_corrupt))

        sw_version = self.maybe_get_version()
        if sw_version not in self.baseline_tag:
            baseline_version = self.attempt_sw_upgrade(self.baseline_tag)
            self.logging.info('Starting SW version installed: {}'.format(baseline_version))
        else:
            self.logging.info('Starting SW version already installed: {}'.format(sw_version))

        log = self.attempt_sw_upgrade(self.new_release_tag, corrupt=file_to_corrupt, expected_msg=expected_msg)
        self.logging.info("Returned from upgrade: {}".format(log))
        assert log, "Upgrade did not fail with expected message: {}".format(expected_msg)

        self.log_complete()
