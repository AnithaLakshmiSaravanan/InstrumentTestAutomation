"""

Base class to test instrument updates

"""
from __future__ import absolute_import

import glob
import os
import re
from typing import Mapping
from zipfile import ZipFile

from framework.assay_general.constants import MINIMAL_PAUSE
from framework.aws.aws import Aws
from framework.comms.threaded_serial_comms import get_buffer
from framework.hardware import hardware
from framework.helpers.helpers import FreyaOutputError
from framework.mux.mux import UsbMux
from framework.mux.storage import mounted_usb_drive
from framework.password.base_test_password import BaseTestPassword
from framework.services.github import RocheGithub
from framework.test.base_constants import BOOTLOADER_USB_TIMEOUT
from framework.util.system import tempdir
from framework.test.base_constants import VERSION_MAP
WIRELESS_MAP = {x["prefix"]: x["wireless"] for x in VERSION_MAP.values()}


AWS_PREFIX = "s3://ldx-artifact-store/Roche-Lumira/instrument-firmware/Release-Artifacts"

# Location for mount point directory on the Raspberry Pi
MOUNT_POINT = '/mnt/usbdrive'

# Upgrade files to copy to the USB drive
RELEASE_FILENAMES = ['loader.ini', 'sysapp.uld', 'sysimage.uld', 'syskeys.txt']

# Number of times to attempt an upgrade
RETRY_ATTEMPTS = 5
CANNOT_GET_VERSION = "Could not determine version"


class BaseTestUpgrade(BaseTestPassword):
    mux = UsbMux()

    @classmethod
    def setup_class(cls, **kwargs):
        # Ensure USB is disconnected before we start
        cls.mux.disconnect()
        try:
            cls.baseline_tag = os.environ['BASELINE_TAG']
            cls.new_release_tag = os.environ['NEW_RELEASE_TAG']
        except KeyError:
            assert False, "Environment variables not set. Upgrade tests must be run from appropriate Jenkins job"
        try:
            super(BaseTestUpgrade, cls).setup_class(**kwargs)
        except FreyaOutputError:
            # Try and restore baseline if corrupted startup
            cls.attempt_sw_upgrade(cls.baseline_tag)

    @classmethod
    def teardown_class(cls, **kwargs):
        super(BaseTestUpgrade, cls).teardown_class(**kwargs)
        cls.clean_usb_drive(strict=False)

    @classmethod
    def clean_usb_drive(cls, strict=True):
        cls.mux.pi()
        # Ensure USB drive has time to connect
        cls.sleep(5)
        cls.logging.debug('Connected USB drive to the Raspberry Pi')

        with mounted_usb_drive(MOUNT_POINT, exists_ok=True) as usb:
            cls.logging.debug('Mounted USB drive on the Raspberry Pi at "{}"'.format(MOUNT_POINT))
            # Remove the upgrade files from the USB drive
            for filename in RELEASE_FILENAMES:
                usb.delete(filename, strict=strict)

        cls.logging.info('Removed the upgrade files on the USB drive')

        # Disconnect and reconnect USB drive to ensure any automated mounts are triggered
        cls.mux.disconnect()
        cls.mux.pi()
        cls.logging.debug('Reconnected USB drive back to the Raspberry Pi')

    @classmethod
    def maybe_get_version(cls):
        """
            Attempt to get software version and fail gracefully
            @return str: version or CANNOT_GET_VERSION
        """
        try:
            instrument_details = cls.get_instrument_details_for_run()
            return str(instrument_details['Instrument Application'])
        except AttributeError:
            return CANNOT_GET_VERSION

    @classmethod
    def power_on_uut_expect_bootloader_msg(cls, expected_msg):
        """
            @param expected_msg: str: string to wait for during bootloader startup
            @return str: log
        """
        # Ensure the buffer is clear
        get_buffer()
        hardware.power_on_uut()
        output = cls.wait_for_serial_output(
            expected_msg,
            timeout=60 * 10,
            test_step=False,
            error_condition=BOOTLOADER_USB_TIMEOUT
        )
        return output

    @classmethod
    def get_aws_upgrade_zip(cls, path, destination):
        glob_pattern = "UpgradeImage*CI*.zip"
        cls.logging.info(f"Retrieve {glob_pattern} from AWS")
        Aws.copy(path, destination,
                 includes=glob_pattern)
        cls.logging.info("Unzip")
        zip_matches = glob.glob(os.path.join(destination, glob_pattern))
        if not zip_matches:
            raise FileNotFoundError(
                f"Could not find downloaded upgrade zip matching {glob_pattern} in {destination}"
            )
        with ZipFile(zip_matches[0], mode='r') as zipped:
            zipped.extractall(destination)
        return destination

    @classmethod
    def get_upgrade_image(cls, tag, destination):
        if tag.startswith("s3://"):
            Aws.copy(tag, destination)
            return destination
        else:
            gh = RocheGithub()
            # Try GitHub first
            if gh.does_release_exist(tag):
                cls.logging.info('Downloading Release-CI zip from GitHub tag {}'.format(tag))
                return gh.download_asset_for_tag(tag, destination)
            else:
                return cls.get_aws_upgrade_zip(f"{AWS_PREFIX}/{tag}/", destination)

    @classmethod
    def attempt_sw_upgrade(cls, tag, corrupt=None, expected_msg=None):
        """
        Do upgrade to named tag, with optional corruption
        @param tag: str: GitHub tag to get upgrade software from
        @param corrupt: Optional str: filename to corrupt after download (or None)
        @param expected_msg: Optional str: message to expect from bootloader if not Hardware Init
        @return str: software version that booted
        """
        with tempdir() as destination:
            download_dir = cls.get_upgrade_image(tag, destination)
            if corrupt:
                cls.corrupt_file_data(str(os.path.join(download_dir, corrupt)), 2)
            cls.logging.info('Performing USB upgrade')
            for _ in range(RETRY_ATTEMPTS):
                # Install image
                output = cls._perform_usb_drive_upgrade(download_dir, expected_msg=expected_msg)
                cls.sleep(MINIMAL_PAUSE)
                if output:
                    sw_version = cls.maybe_get_version()
                    if sw_version == CANNOT_GET_VERSION or sw_version in tag:
                        return sw_version
            else:
                assert False, 'FAIL: Instrument did not perform upgrade'

    @classmethod
    def _perform_usb_drive_upgrade(cls, release_dir, expected_msg=None):
        """
            Turn off the instrument, prepare and connect the USB drive, turn on the instrument.
            @param release_dir: str: path to pi location of files to copy to USB
            @param expected_msg: Optional str: message expected from bootloader, or None for normal boot
            @return str: software version installed
        """
        cls.logging.info('Power off the instrument')
        cls.power_off_uut()
        cls.sleep(30)
        cls._prepare_usb_drive_for_upgrade(release_dir)
        # Connect the USB drive to the instrument
        cls.mux.instrument()
        cls.sleep(5)
        cls.logging.debug('Connected USB drive to the instrument')
        cls.logging.info('Power on the instrument')
        # Extend default `HARDWARE_INIT_COMPLETE` timeouts during power-ons
        if expected_msg:
            return cls.power_on_uut_expect_bootloader_msg(expected_msg=expected_msg)
        else:
            return cls.power_on_uut(hardware_init_timeout=20 * 60, error_condition=BOOTLOADER_USB_TIMEOUT)

    @classmethod
    def _prepare_usb_drive_for_upgrade(cls, release_dir):
        """Prepare the USB drive on the Raspberry Pi for connection to the instrument."""
        # Connect the USB drive to the Raspberry Pi
        cls.mux.pi()
        # Ensure USB drive has time to connect
        cls.sleep(5)
        cls.logging.debug('Connected USB drive to the Raspberry Pi')

        with mounted_usb_drive(MOUNT_POINT, exists_ok=True) as usb:
            cls.logging.debug('Mounted USB drive on the Raspberry Pi at "{}"'.format(MOUNT_POINT))
            # Copy the upgrade files onto the USB drive
            for filename in RELEASE_FILENAMES:
                cls.logging.info(f"Copying {filename} to USB drive")
                usb.copy(os.path.join(release_dir, filename), filename)

        cls.logging.info('Copied the upgrade files onto the USB drive')

        cls.mux.disconnect()
        cls.logging.debug('Disconnected USB drive from the Raspberry Pi')
        cls.logging.info('Prepared the USB drive for upgrade')

    def retrieve_wireless_messages(self, baseline_version, upgrade_version):
        """
        Based on the versions given, work out the audit log messages to look for on wireless upgrade
        @param baseline_version: start SW version
        @param upgrade_version: end SW version
        @return: list of (audit_log_message, error_if_not_found) tuples for auditlog_checklist
        """
        # Get just the X.YY part of the version number
        prefix_baseline = baseline_version[0:4]
        prefix_upgrade = upgrade_version[0:4]
        self.logging.info("Lookup versions {} and {} in {}".format(prefix_baseline, prefix_upgrade, WIRELESS_MAP))
        if prefix_baseline in WIRELESS_MAP and prefix_upgrade in WIRELESS_MAP:
            if WIRELESS_MAP[prefix_baseline] != WIRELESS_MAP[prefix_upgrade]:
                return [
                    ("INFO | Updated Wireless Module Firmware", "Did not get update complete message in audit log"),
                    ("INFO | Fitlinxx App Update Reqd : Expected app ver -> {}, Current app ver -> {}".format(
                        WIRELESS_MAP[prefix_upgrade], WIRELESS_MAP[prefix_baseline]),
                     "Did not get update required message in audit log"),
                ]
        return []

    @staticmethod
    def compare_results_across_versions(baseline_tr_show, new_release_tr_show):
        """
         Check the latest test result has the same values as the earlier test result.
         NOTE: The comparison checks if the TR SHOWs are exactly equal OR if all fields in the baseline
         TR SHOW are the same as the values in new release TR SHOW i.e., the new release may have additional
         fields which are not in the baseline.
        """

        def _iter_subset_comparison(a, b):
            """ Check if all key/value pairs of `a` are also key/value pairs of `b` """
            for key in a.keys():
                if key not in b:
                    yield False
                elif isinstance(a[key], Mapping) and isinstance(b[key], Mapping):
                    for result in _iter_subset_comparison(a[key], b[key]):
                        yield result
                else:
                    yield a[key] == b[key]

        new_release_tr_dict = new_release_tr_show._convert_config_to_dict()
        baseline_tr_dict = baseline_tr_show._convert_config_to_dict()
        # Handle general user case change on upgrades
        new_release_tr_dict['USER']['name'] = new_release_tr_dict['USER']['name'].lower()
        baseline_tr_dict['USER']['name'] = baseline_tr_dict['USER']['name'].lower()
        assert _iter_subset_comparison(baseline_tr_dict,
                                       new_release_tr_dict), "Did not see all old fields in new result"

    def list_files_in_directory(self, path):
        """
        List the files in a given settings directory on the instrument
        @param dir: name of settings subdirectory to check
        @return: list of filenames in the directory
        """
        log = self.wait_for_serial_output("RSP:{TYPE:file, STATUS:OK_STATUS",
                                          wrapped_command=f"file dir {path}",
                                          test_step=True)
        matches = re.findall(r'\(\s*\d+ B\)\s+(\S+)', log)
        return matches

    def get_file_crc(self, filepath):
        """
        Get the CRC value for a given file on the instrument
        @param filepath: path to file to get CRC for
        @return: CRC value for the file as string of hex digits
        """
        log = self.wait_for_serial_output("RSP:{TYPE:file, STATUS:OK_STATUS",
                                          wrapped_command=f"file crc {filepath}",
                                          test_step=True)
        match = re.search(r'CRC=([a-fA-F0-9]+)', log)
        assert match, f"Could not find CRC value in response for {filepath}"
        return match.group(1)

    def get_crcs_from_dir(self, path):
        """
        Get the CRC values from all files in a given settings directory on the instrument
        @param dir: name of settings subdirectory to check
        @return: dict of filename to CRC value for all files in the directory
        """
        crc_dict = {}
        for file in self.list_files_in_directory(path):
            crc_dict[file] = self.get_file_crc(os.path.join(path, file))
        return crc_dict
