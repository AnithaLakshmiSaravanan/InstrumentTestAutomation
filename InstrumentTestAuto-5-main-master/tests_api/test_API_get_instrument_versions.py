from __future__ import absolute_import
import re

from framework.test.base_constants import TEST_START, TEST_COMPLETE
from framework.test.test import BaseTestCase


class TestVersionRecord(BaseTestCase):

    startup_log = None

    @classmethod
    def setup_class(cls, **kwargs):
        cls.logging.info("TestVersionRecord.setup_class() start")
        cls.startup_log = super(TestVersionRecord, cls).setup_class()
        cls.logging.info("TestVersionRecord.setup_class() end")

    def get_full_instrument_details_for_run(self):
        """ this method gets 'network instrumentVersions' details from the instrument
        and returns all the versions listed below.

        Version Details required by P0018-DOUT-00006:
        Instrument HW Version
        Instrument Serial Number
        Instrument Application Version
        Instrument Pending Application Version
        Instrument Bootloader Version
        CPLD Version
        MCU EEPROM Version
        Optics EEPROM Version
        Platform Version
        POC Wireless Module Serial Number
        POC Wireless Module Application Version
        POC Wireless Module Bootloader Version
        NFC Module FW Version

        @return: gathered_details : dict
        """

        console_output_raw = self.get_network_instrument_versions()
        console_output = console_output_raw.replace('\r', '').split('\n')

        gathered_details = {}

        params_names = ["Instrument Hardware",
                        "Instrument Serial Number",
                        "Instrument Application",
                        "Instrument Pending Application",
                        "Instrument Bootloader",
                        "CPLD",
                        "MCU EEPROM",
                        "Optical EEPROM",
                        "Platform",
                        "POC Wireless Module Serial Number",
                        "POC Wireless Module Application",
                        "POC Wireless Module Bootloader",
                        "NFC Module Firmware",
                        ]
        for name in params_names:
            for line in console_output:
                p = r"LOG:\s+{}:\s*(.+)".format(name)
                m = re.match(p, line)
                if m:
                    matched = m.group(1)
                    self.logging.info('Parameter match: {}: {}'.format(name, matched))
                    gathered_details[name] = matched
                    break
            if name not in gathered_details:
                gathered_details[name] = None

        return gathered_details

    def test_instrument_version_record(self):
        """
        This test covers two requirements:
            1. check "Sending network cmd -- SetDataRecord (InstrumentVerRecord)" in startup to cover V5P2-SSYSREQ-14645
            2. check for network instrumentVersion content that we partially cover V5P2-SSYSREQ-18320 (see MW test
               V5P2-SSYSVRF-7502 for full test)
        @return: N/A
        """

        title = "Check instrument version record sending and content"

        self.logging.info(TEST_START + title)
        assert "LOG: SCH - Sending network cmd -- SetDataRecord (InstrumentVerRecord) --" in self.startup_log

        versions = self.get_full_instrument_details_for_run()
        self.logging.info("Versions retrieved: {}".format(versions))
        assert all(versions.values())

        self.logging.info(TEST_COMPLETE + title)
