"""
Created 8 June 2023

@author: SS

"""
from __future__ import absolute_import
import os

from framework.assay_general.constants import LOT_DIRECTORY
from framework.mux.mux import UsbMux
from framework.mux.storage import mounted_usb_drive
from framework.test.test import BaseTestCase

# Location for mount point directory on the Raspberry Pi
MOUNTPOINT = '/mnt/usbdrive'

# Location of test lot file directory on the Raspberry Pi
PI_HOME_DIR = os.environ.get("HOME", "/home/pi")
PI_LCT_DIR = os.path.join(os.getenv("WORKSPACE"), "framework", "LCT", "expired_and_unexpired")
# Required copy destination of the lot file directory on the USB drive
USB_DRIVE_LOT_DIR = 'LCT'

EXPECTED_UPDATED = 6
EXPECTED_EXPIRED = 3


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

    def get_lcf_load_count_from_audit_log(self, auditlog):
        """
        Retrieve audit log and get the count of expired and updated lot files loaded
        @return: tuple (int: updated_count, int: expired_count)
        """
        REGEXP_EXPIRED = r"USB Lot Updater - (\d+) Expired Lot Files Not Updated"
        REGEXP_UPDATED = r"USB Lot Updater - Success - (\d+) Lot Files Updated via USB"
        updated_count = int(self.find_str_in_audit_log_list(REGEXP_UPDATED, auditlog, use_regexp=True).group(1))
        expired_match = self.find_str_in_audit_log_list(REGEXP_EXPIRED, auditlog, use_regexp=True)
        if expired_match:
            expired_count = int(expired_match.group(1))
        else:
            expired_count = 0
        return updated_count, expired_count

    def test_file_loads_on_boot(self):
        """
        GIVEN a USB drive is inserted into the instruments USB port
        AND the USB drive contains a folder named 'LCT' at root which contains a valid lot file
        WHEN the instrument is powered on
        THEN the lot file is read from the USB drive and saved to the instrument
        """

        self.power_on_usb_drive_connected_instrument()

        # Get audit log
        auditlog = self.read_auditlog_file()
        self.logging.info("AUDITLOG START\n{}\nAUDITLOG END".format(auditlog))

        # Confirm the LCF/LSC are installed
        output = self.file_dir(LOT_DIRECTORY)
        pi_file_list = os.listdir(PI_LCT_DIR)
        for file in pi_file_list:
            lot_number = file.split(".")[0]
            self.logging.info("Check for loading of lot " + lot_number)
            lcf = lot_number + ".LCF"
            lot_script = lot_number + ".LSC"
            if lot_number[0] == '2':
                # All the in-date lot files number begin with 2
                assert lcf in output, '"{}" LCF not loaded'.format(lot_number)
                assert lot_script in output, '"{}" LSC not loaded'.format(lot_number)
                assert self.find_str_in_audit_log_list("Lot file + script " + lot_number, auditlog), (
                    "Loading {} not in audit log".format(lot_number))
            else:
                # Should NOT be loaded
                assert lcf not in output, '"{}" LCF unexpectedly loaded'.format(lot_number)
                assert lot_script not in output, '"{}" LSC unexpectedly loaded'.format(lot_number)
                assert self.find_str_in_audit_log_list("Lot file {} parsing failure".format(lot_number), auditlog), (
                    "Expired {} not in audit log".format(lot_number))

        # Check audit log for totals
        updated_count, expired_count = self.get_lcf_load_count_from_audit_log(auditlog)
        assert updated_count == EXPECTED_UPDATED, \
            "Audit log did not show expected number of lot files updated during boot"
        assert expired_count == EXPECTED_EXPIRED, \
            "Audit log did not show expected number of lot files expired during boot"

        self.disconnect_usb_drive()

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
