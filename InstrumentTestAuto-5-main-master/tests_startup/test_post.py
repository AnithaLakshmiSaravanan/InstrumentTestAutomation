from __future__ import absolute_import
from framework.test.base_constants import TEST_START, TEST_COMPLETE, ASSERTION_ERROR, TEST_STEP
from framework.test.test import BaseTestCase


class TestPOST(BaseTestCase):
    startup_log = None
    startup_log_lines = None

    @classmethod
    def setup_class(cls, **kwargs):
        cls.startup_log = super(TestPOST, cls).setup_class()
        cls.startup_log_lines = cls.startup_log.replace('\r', '').split("\n")

    def test_post_before_application(self):
        """
        When the instrument is powered on, Power On Self Test is performed before the main application (Freya software)
        starts up. Not to be confused with start up self tests e.g. spectrometer self test that the application performs
        """
        # Debug variant required, post_messages not available on CI builds
        self.log_start("V5P2-SSYSVRF-6517 verify POST performed before main application starts", "Debug")

        post_messages = (("LOG: Powering ON", ASSERTION_ERROR + "Application start message not found"),
                         ("Clock frequency OK", ASSERTION_ERROR + "Clock frequency message not found"),
                         ("Full RAM Test OK", ASSERTION_ERROR + "RAM message not found"),
                         ("Start-up FLASH 32-bit CRC", ASSERTION_ERROR + "CRC message not found"),
                         ("Start-up FLASH 32-bit CRC", ASSERTION_ERROR + "CRC message not found"),
                         ("Start-up CPU Test OK", ASSERTION_ERROR + "CPU message not found")
                         )

        self.auditlog_checklist(post_messages, audit_log=self.startup_log_lines, ordered=True)

        self.log_complete()
