from __future__ import absolute_import
import os

from framework.config.ui_strings import UI_STRINGS
from framework.test.base_constants import TEST_START, TEST_COMPLETE
from base_test_usb import BaseTestUsb

PI_LCT_DIR = os.path.join(os.getenv("WORKSPACE"), "framework", "LCT", "uom")


class TestInstallUomSignificantLcf(BaseTestUsb):
    def setup(self):
        super(TestInstallUomSignificantLcf, self).setup(PI_LCT_DIR)

    def test_install_uom_significant_lcf(self):
        title = "USB installs even if significantly different LCF"
        self.logging.info(TEST_START + title)
        old_lot_no = "5000501"
        old_lot = "uom/File A.lct"
        new_lot_no = "5000255"

        assert self.overwrite_and_program_new_lot_file(lct_file_path=old_lot)
        self.settings_install_lcf()

        log = self.power_on_usb_drive_connected_instrument()
        assert UI_STRINGS.SELFTEST_ERROR_GUI not in log, \
            "Unexpected 115 error on startup"
        assert "LOG: Saved LOT file {}".format(new_lot_no) in log, \
            "Expected lot file to install via USB"
        assert "lot {} supported, significant change: 1, update table: 1, old version: 0".format(new_lot_no) in log, \
            "Expected UOM significant change"
        count = self.check_lot_files_installed(expected=[new_lot_no])
        self.logging.info("Files in lot dir on Instrument: {}".format(count))
        assert count == 4, "Expected 2x2=4 lot files on Instrument"

        self.logging.info(TEST_COMPLETE + title)
