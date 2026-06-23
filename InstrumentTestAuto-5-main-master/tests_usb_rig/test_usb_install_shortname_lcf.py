from __future__ import absolute_import
import os

from framework.config.ui_strings import UI_STRINGS
from framework.test.base_constants import TEST_START, TEST_COMPLETE
from base_test_usb import BaseTestUsb

PI_LCT_DIR = os.path.join(os.getenv("WORKSPACE"), "framework", "LCT", "shortname")


class TestInstallShortnameLcf(BaseTestUsb):
    def setup(self):
        super(TestInstallShortnameLcf, self).setup(PI_LCT_DIR)

    def test_install_shortname_lcf(self):
        title = "Don't install LCF from USB if filename is not 7 digits long, and don't error 115"
        self.logging.info(TEST_START + title)

        log = self.power_on_usb_drive_connected_instrument()
        assert UI_STRINGS.SELFTEST_ERROR_GUI not in log, \
            "Unexpected 115 error on startup"
        assert "ERROR_USB_STICK_LOT_UPDATER_NOT_FOUND" in log, \
            "Expected no LCFs to be found"
        count = self.check_lot_files_installed(expected=[])
        self.logging.info("Files in lot dir on Instrument: {}".format(count))
        assert count == 0, "Expected no lot files on Instrument"

        self.logging.info(TEST_COMPLETE + title)
