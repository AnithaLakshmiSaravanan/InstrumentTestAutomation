"""
Note: Must be run on a CI rig that has a USB Mux connected
currently maxim-dev-e2-s044 is the only rig configured as such
"""
from __future__ import absolute_import
from parameterized import parameterized

from framework.mux.mux import UsbMux
from framework.page_objects.errors import ok_button_102_error
from framework.test.base_constants import TEST_COMPLETE, TEST_START, MANUFACTURER_PWD, MAX_AUDITLOG_LINES, \
    AUDITLOG_EXPORT_ERROR, AUDITLOG_EXPORT_REMOVED, AUDITLOG_EXPORT_NO_USB
from framework.test.test import BaseTestCase

# Location for mount point directory on the Raspberry Pi
MOUNTPOINT = '/mnt/usbdrive'

PARAMS_ERRORS = [
    ("Offload of large audit log Error: no USB", False, False,
     AUDITLOG_EXPORT_NO_USB, "Expected to get no usb mounted error"),
    ("Offload of large audit log Error: USB removed", True, True,
     AUDITLOG_EXPORT_REMOVED, "Expected to get file open/close error"),
]


class TestAuditLogUsbFail(BaseTestCase):

    def setup(self):
        super(TestAuditLogUsbFail, self).setup()
        self.mux = UsbMux()
        self.logging.debug("TestAuditLogUsbFail.setup()")

    def teardown(self):
        # Disconnect and reconnect USB drive to ensure any automated mounts are triggered
        self.mux.disconnect()
        self.mux.pi()
        self.logging.debug('Reconnected USB drive back to the Raspberry Pi for auto-mounts')

    def export_auditlog_scenario(self, usb_inserted, usb_removed):
        if usb_inserted:
            self.mux.instrument()
            # Ensure USB drive has time to connect
            self.logging.info('Connected USB drive to the instrument')
        else:
            self.mux.disconnect()
        # Give time to register
        self.sleep(5)

        self.logging.info('Start Export Audit log to USB')
        self.do_login(MANUFACTURER_PWD)

        if usb_removed:
            self.logging.info('Wait 5s then disconnect')
            self.sleep(5)
            self.mux.disconnect()

    @parameterized.expand(PARAMS_ERRORS)
    def test_auditlog_usb_fail(self, test_description, usb_inserted, usb_removed, expected_error, assert_text):
        self.logging.info(TEST_START + test_description)

        audit_size = self.get_audit_log_count()
        if audit_size < MAX_AUDITLOG_LINES:
            self.add_audit_log_lines(MAX_AUDITLOG_LINES)

        self.export_auditlog_scenario(usb_inserted, usb_removed)
        log = self.wait_for_serial_output(AUDITLOG_EXPORT_ERROR)
        assert expected_error in log, assert_text

        self.logging.info("Clear error modal")
        self.touch_ui_object(ok_button_102_error)

        self.logging.info(TEST_COMPLETE + test_description)
