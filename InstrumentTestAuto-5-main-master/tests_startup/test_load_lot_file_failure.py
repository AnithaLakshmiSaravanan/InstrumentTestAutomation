from __future__ import absolute_import
import os

from framework.config.ui_strings import UI_STRINGS
from framework.mux.mux import UsbMux
from framework.mux.storage import mounted_usb_drive
from framework.test.base_constants import TEST_START, TEST_COMPLETE
from framework.test.test import BaseTestCase

# Location for mount point directory on the Raspberry Pi
MOUNTPOINT = '/mnt/usbdrive'

# Location of test lot file directory on the Raspberry Pi
PI_HOME_DIR = os.environ.get("HOME", "/home/pi")
PI_LCT_DIR = os.path.join(os.getenv("WORKSPACE"), "framework", "LCT_BAD")
# Required copy destination of the lot file directory on the USB drive
USB_DRIVE_LOT_DIR = 'LCT'


class TestLoadLotFileOnBoot(BaseTestCase):

    def setup(self):
        """Prepare the USB drive on the Raspberry Pi for connection to the instrument."""
        self.mux = UsbMux()
        self.logging.info("PI LCF dir contents: {}".format(os.listdir(PI_LCT_DIR)))
        # Connect the USB drive to the Raspberry Pi
        self.mux.pi()
        # Ensure USB drive has time to connect
        self.sleep(5)
        self.logging.debug('Connected USB drive to the Raspberry Pi')

        with mounted_usb_drive(MOUNTPOINT, exists_ok=True) as usb:
            self.logging.debug('Mounted USB drive on the Raspberry Pi at "{}"'.format(MOUNTPOINT))
            # Upload the lot file directory
            usb.copy(PI_LCT_DIR, USB_DRIVE_LOT_DIR)
            self.logging.info('Copied the lot file directory onto the USB drive:')
            self.logging.info(os.listdir(os.path.join(MOUNTPOINT, USB_DRIVE_LOT_DIR)))

        self.mux.disconnect()
        self.logging.debug('Disconnected USB drive from the Raspberry Pi')
        self.logging.info('Prepared USB drive for tests')

    def teardown(self):
        """Clean-up and unmount the USB drive on the Raspberry Pi"""
        self.mux.pi()
        # Ensure USB drive has time to connect
        self.sleep(5)
        self.logging.debug('Connected USB drive to the Raspberry Pi')

        with mounted_usb_drive(MOUNTPOINT, exists_ok=True) as usb:
            self.logging.debug('Mounted USB drive on the Raspberry Pi at "{}"'.format(MOUNTPOINT))
            # Upload the lot file directory
            usb.delete(USB_DRIVE_LOT_DIR)
            self.logging.debug('Deleted "{}" directory on USB drive'.format(USB_DRIVE_LOT_DIR))
            self.logging.info('Deleted the lot file directory on the USB drive')

        # Disconnect and reconnect USB drive to ensure any automated mounts are triggered
        self.mux.disconnect()
        self.mux.pi()
        self.logging.debug('Reconnected USB drive back to the Raspberry Pi for auto-mounts')

    def test_file_load_fail_on_boot(self):
        title = "Check for error on corrupt USB file load"
        self.logging.info(TEST_START + title)

        log = self.power_on_usb_drive_connected_instrument()

        bad_lot = "4000001"

        assert "ERROR: ERROR_NFC_CRYPTO_FAIL | Failed to process USB lot file {}.lct".format(bad_lot) in log, \
            "Expected error with lot {}.lct".format(bad_lot)
        assert "ERROR: ERROR_NFC_CRYPTO_FAIL | USB Lot Updater - Failure during update attempt" in log, \
            "Expected USB Lot Update fail"
        assert UI_STRINGS.SELFTEST_ERROR_GUI in log, \
            "Expected 115 error on GUI"

        # Confirm the LCF/LSC are not installed
        self.check_lot_file_presence(bad_lot, should_be_deleted=True)

        self.disconnect_usb_drive()
        self.logging.info(TEST_COMPLETE + title)

    def power_on_usb_drive_connected_instrument(self):
        """Connect the USB drive to the instrument and power on"""
        self.mux.instrument()
        # Ensure USB drive has time to connect
        self.sleep(5)
        self.logging.debug('Connected USB drive to the instrument')
        log = self.restart_uut()
        self.logging.debug('Powered on the instrument')
        return log

    def disconnect_usb_drive(self):
        """disconnect the USB drive"""
        self.mux.disconnect()
        self.logging.debug('Disconnected USB drive from the instrument')
