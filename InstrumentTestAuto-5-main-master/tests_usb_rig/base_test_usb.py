from __future__ import absolute_import

import os
import re

from framework.assay_general.base_test_general import BaseTestGeneral
from framework.assay_general.constants import LOT_DIRECTORY
from framework.mux.mux import UsbMux
from framework.mux.storage import mounted_usb_drive

# Location for mount point directory on the Raspberry Pi
MOUNTPOINT = '/mnt/usbdrive'

# Location of test lot file directory on the Raspberry Pi
PI_HOME_DIR = os.environ.get("HOME", "/home/pi")
# Required copy destination of the lot file directory on the USB drive
USB_DRIVE_LOT_DIR = 'LCT'


class BaseTestUsb(BaseTestGeneral):

    def setup(self, pi_lot_file_path):
        """Prepare the USB drive on the Raspberry Pi for connection to the instrument."""
        self.pi_lot_file_path = pi_lot_file_path
        self.mux = UsbMux()
        # Connect the USB drive to the Raspberry Pi
        self.mux.pi()
        # Ensure USB drive has time to connect
        self.sleep(5)
        self.logging.debug('Connected USB drive to the Raspberry Pi')

        with mounted_usb_drive(MOUNTPOINT, exists_ok=True) as usb:
            self.logging.debug('Mounted USB drive on the Raspberry Pi at "{}"'.format(MOUNTPOINT))
            # Upload the lot file directory
            usb.copy(self.pi_lot_file_path, USB_DRIVE_LOT_DIR)
            self.logging.info('Copied the lot file directory {} onto the USB drive:'.format(pi_lot_file_path))
            self.logging.info(os.listdir(os.path.join(MOUNTPOINT, USB_DRIVE_LOT_DIR)))

        self.mux.disconnect()
        self.logging.debug('Disconnected USB drive from the Raspberry Pi')
        self.logging.info('Prepared USB drive for tests')

    def teardown(self):
        """Clean-up and unmount the USB drive on the Raspberry Pi"""
        self.disconnect_usb_drive()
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

    def get_lcf_load_count_from_audit_log(self):
        """
        Retrieve audit log and get the count of expired and updated lot files loaded
        @return: tuple (int: updated_count, int: expired_count)
        """
        auditlog = self.read_auditlog_file()
        REGEXP_EXPIRED = r"USB Lot Updater - (\d+) Expired Lot Files Not Updated"
        REGEXP_UPDATED = r"USB Lot Updater - Success - (\d+) Lot Files Updated via USB"
        updated_count = int(self.find_str_in_audit_log_list(REGEXP_UPDATED, auditlog, use_regexp=True).group(1))
        expired_match = self.find_str_in_audit_log_list(REGEXP_EXPIRED, auditlog, use_regexp=True)
        if expired_match:
            expired_count = int(expired_match.group(1))
        else:
            expired_count = 0
        return updated_count, expired_count

    def check_lot_files_installed(self, expected):
        """
        Check that lot files are loaded as expected. Any others are an error
        @param expected: list of str: lot files expected to be installed
        @return: int: number of files in directory
        """
        # Confirm the LCF/LSC are installed (or not)
        output = self.file_dir(LOT_DIRECTORY)
        pi_file_list = os.listdir(self.pi_lot_file_path)
        for file in pi_file_list:
            lot_number = file.split(".")[0]
            self.logging.info("Check for loading of lot " + lot_number)
            lcf = lot_number + ".LCF"
            lot_script = lot_number + ".LSC"
            if lot_number in expected:
                assert lcf in output, '"{}" LCF not loaded'.format(lot_number)
                assert lot_script in output, '"{}" LSC not loaded'.format(lot_number)
            else:
                # Should NOT be loaded
                assert lcf not in output, '"{}" LCF unexpectedly loaded'.format(lot_number)
                assert lot_script not in output, '"{}" LSC unexpectedly loaded'.format(lot_number)
        match = re.search(r'Listing.*STATUS:OK_STATUS', output, re.MULTILINE | re.DOTALL)
        return len(match.group(0).split('\n')) - 4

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
