from __future__ import absolute_import

import os

from tests_upgrading.BaseTestUpgrade import BaseTestUpgrade


# s3://ldx-artifact-store/Roche-Lumira/instrument-firmware/Instrument-RC-Pipeline/dev/6/USB_Images/DEV_Bootloader/Release_CI/
# 1.30.0.bb27d18.RC10


class TestUpgradingDevBootloaderImage(BaseTestUpgrade):

    @classmethod
    def setup_class(cls, **kwargs):
        cls.logging.info("Test specific setup_class START")
        cls.mux.disconnect()
        cls.power_off_uut()
        cls.baseline_tag = os.environ['BASELINE_TAG']
        cls.new_release_tag = os.environ['NEW_RELEASE_TAG']
        cls.rewrite_bootloader()
        cls.logging.info("Test specific setup_class END")

    def teardown(self):
        self.logging.info("Test specific teardown")
        self.flash_if_unresponsive = False
        self.logging.info("Restore good version {}".format(self.baseline_tag))
        baseline_version = self.attempt_sw_upgrade(self.baseline_tag)
        self.logging.info("Version {} restored".format(baseline_version))

    def test_upgrade_dev_bootloader_image(self):
        expected_msg = "unpackImageHeader:129 bad header type, wrong cipher, or activate code"
        self.log_start('System upgrade with USB image meant for dev bootloader')

        sw_version = self.maybe_get_version()

        if sw_version not in self.baseline_tag:
            baseline_version = self.attempt_sw_upgrade(self.baseline_tag)
            self.logging.info('Starting SW version installed: {}'.format(baseline_version))
        else:
            self.logging.info('Starting SW version already installed: {}'.format(sw_version))

        log = self.attempt_sw_upgrade(self.new_release_tag, expected_msg=expected_msg)
        self.logging.info("Returned from upgrade: {}".format(log))
        assert log, "Upgrade did not fail with expected message: {}".format(expected_msg)

        self.log_complete()
