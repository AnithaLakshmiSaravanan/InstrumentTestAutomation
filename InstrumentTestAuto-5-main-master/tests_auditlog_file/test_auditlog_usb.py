"""
Note: Must be run on a CI rig that has a USB Mux connected
currently maxim-dev-e2-s044 is the only rig configured as such
"""
from __future__ import absolute_import

import os
import re

import numpy as np

from framework.mux.mux import UsbMux
from framework.mux.storage import mounted_usb_drive
from framework.test.base_constants import TEST_COMPLETE, TEST_START, MANUFACTURER_PWD, MAX_AUDITLOG_LINES
from framework.test.test import BaseTestCase

# Max time is not a requirement, but a "reasonable" time with plenty of margin over typical 24s
MAX_USB_EXPORT_TIME = 60.0
ITERATIONS = 10
REGEXP_DATE = r"\[(\d+-\d+-\d+T\d+:\d+:\d+\.\d+)\]\s*"

# Location for mount point directory on the Raspberry Pi
MOUNTPOINT = '/mnt/usbdrive'


class TestAuditLogUsb(BaseTestCase):

    def setup(self):
        """Always run at the start of each test"""
        self.mux = UsbMux()
        """Prepare the USB drive on the Raspberry Pi for connection to the instrument."""
        self.usb_file_list()
        self.mux.disconnect()
        self.logging.debug('Disconnected USB drive from the Raspberry Pi')

    def usb_file_list(self):
        # Connect the USB drive to the Raspberry Pi
        self.mux.pi()
        # Ensure USB drive has time to connect
        self.sleep(5)
        self.logging.debug('Connected USB drive to the Raspberry Pi')

        with mounted_usb_drive(MOUNTPOINT, exists_ok=True) as usb:
            self.logging.info('Mounted USB drive on the Raspberry Pi at "{}"'.format(MOUNTPOINT))
            files = os.listdir(usb.path)
            self.logging.info(f"Files on USB: {files}")

    def read_from_usb(self, filename):
        # Connect the USB drive to the Raspberry Pi
        self.mux.pi()
        # Ensure USB drive has time to connect
        self.sleep(5)
        self.logging.debug('Connected USB drive to the Raspberry Pi')

        with mounted_usb_drive(MOUNTPOINT, exists_ok=True) as usb:
            self.logging.debug('Mounted USB drive on the Raspberry Pi at "{}"'.format(MOUNTPOINT))
            with open(usb.path + "/" + filename) as auditlog:
                return auditlog.readlines()

    def teardown(self):
        super(TestAuditLogUsb, self).teardown_class()
        # Disconnect and reconnect USB drive to ensure any automated mounts are triggered
        self.mux.disconnect()
        self.mux.pi()
        self.logging.debug('Reconnected USB drive back to the Raspberry Pi for auto-mounts')

    def timestamped_match(self, regexp, log):
        """
        Given regexp,
        @param regexp: str: regular expression with a match group
        @param log: str: log
        @return: (datetime, str) tuple of date and match
        """
        match = re.search(REGEXP_DATE + regexp, log)
        if match:
            return (self.console_datetime(match.group(1)),
                    str(match.group(2)))
        else:
            raise RuntimeError("Failed to extract timestamp and string")

    def offload_audit_log(self):
        """
        Offload audit log and return time to offload in seconds
        @return: int
        """

        self.mux.instrument()
        self.wait_for_serial_output("LOG: GUI: Found a USB stick", test_step=True)
        self.logging.info('Connected USB drive to the instrument')

        self.logging.info('Export Audit log to USB')
        self.do_login(MANUFACTURER_PWD)
        log = self.wait_for_serial_output("GUI Auditlog offload success",
                                          timeout=60,
                                          clear_timestamps=False,
                                          error_condition="GUI: Auditlog offload error",
                                          test_step=True)
        instrument_count = self.get_audit_log_count()

        dump_start, log_fname = self.timestamped_match(r"LOG: Generated usb audit log file name: (\S+_AL.log)",
                                                       log)
        audit_log_lines = self.read_from_usb(log_fname)
        self.logging.info("Audit log {} has {} lines ({} on instrument)".format(log_fname,
                                                                                len(audit_log_lines),
                                                                                instrument_count))
        self.logging.info("--Last 5 lines:" + ''.join(audit_log_lines[-5:]))
        assert instrument_count == len(audit_log_lines) + 1, \
            "Instrument count does not agree with USB file (should be 1 extra)"
        assert "INFO | Audit log retrieval to USB Stick started" in audit_log_lines[-1], \
            "Last audit log line should be start of audit log retrieval"

        dump_end, _ = self.timestamped_match(r"LOG: Audit log retrieval to USB Stick (completed)", log)
        dump_duration = (dump_end - dump_start).total_seconds()
        return dump_duration

    def test_auditlog_usb(self):
        test_description = "USB offload of large audit log a number of times and confirm content readable"
        self.logging.info(TEST_START + test_description)

        timings = []

        self.add_audit_log_lines(MAX_AUDITLOG_LINES)


        for _ in range(ITERATIONS):
            dump_duration = self.offload_audit_log()
            timings.append(dump_duration)
            self.logging.info("USB export took {}s".format(dump_duration))

        self.logging.info("Max {}s Min {}s Average {}s".format(max(timings), min(timings), np.mean(timings)))
        assert max(timings) < MAX_USB_EXPORT_TIME, "Longest export took longer than {}s".format(MAX_USB_EXPORT_TIME)

        self.logging.info(TEST_COMPLETE + test_description)
