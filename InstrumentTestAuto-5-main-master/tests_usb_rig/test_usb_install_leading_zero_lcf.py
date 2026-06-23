from __future__ import absolute_import
import os

from framework.config.ui_strings import UI_STRINGS
from framework.test.base_constants import TEST_START, TEST_COMPLETE
from base_test_usb import BaseTestUsb

PI_LCT_DIR = os.path.join(os.getenv("WORKSPACE"), "framework", "LCT", "leading_zero")


class TestInstallLeadingZeroLcf(BaseTestUsb):
    def setup(self):
        super(TestInstallLeadingZeroLcf, self).setup(PI_LCT_DIR)

    def test_install_leading_zero_lcf(self):
        title = "Install LCF from USB if filename has leading zeroes"
        self.logging.info(TEST_START + title)

        log = self.power_on_usb_drive_connected_instrument()
        assert UI_STRINGS.SELFTEST_ERROR_GUI not in log, \
            "Unexpected 115 error on startup"
        assert "Saved LOT file 0000425" in log, "Expected saving message for lot 425"
        count = self.check_lot_files_installed(["0000425"])
        self.logging.info("Files in lot dir on Instrument: {}".format(count))
        assert count == 2, "Expected lot files for 1 lot on Instrument"

        self.logging.info(TEST_COMPLETE + title)
