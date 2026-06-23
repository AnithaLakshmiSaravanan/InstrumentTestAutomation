from __future__ import absolute_import
import os

from framework.config.ui_strings import UI_STRINGS
from framework.test.base_constants import TEST_START, TEST_COMPLETE
from base_test_usb import BaseTestUsb

PI_LCT_DIR = os.path.join(os.getenv("WORKSPACE"), "framework", "LCT", "misnumbered")


class TestInstallMisnumberedLcf(BaseTestUsb):
    def setup(self):
        super(TestInstallMisnumberedLcf, self).setup(PI_LCT_DIR)

    def test_install_misnumbered_lcf(self):
        title = "Get an error and don't install LCF from USB if filename doesnt match lot file number"
        self.logging.info(TEST_START + title)

        log = self.power_on_usb_drive_connected_instrument()
        assert UI_STRINGS.SELFTEST_ERROR_GUI in log, \
            "Expected 115 error on startup due to misnumbered LCF"
        assert ("ERROR: ERROR_USB_STICK_LOT_NUM_INCONSISTENT | USB lot file 5000303.lct not saved. Lot number within "
                "LCT header (425) does not match lot file name") in log, "Expected mismatch error for lot 425/5000303"
        count = self.check_lot_files_installed(expected=[])
        self.logging.info("Files in lot dir on Instrument: {}".format(count))
        assert count == 0, "Expected no lot files on Instrument"

        self.logging.info(TEST_COMPLETE + title)
