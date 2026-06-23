"""
Not a test, per se, but code to rewrite the bootloader to a rig.
Note that it just writes the bootloader.
The main instrument software will stay as-is
"""
from __future__ import absolute_import

from framework.assay_general.base_test_general import BaseTestGeneral
from framework.assay_general.constants import SPECTRO_COMMAND_COMPLETE, LIST_COMMAND_ACCEPTED
from framework.mux.mux import UsbMux
from framework.test.test import BaseTestCase
from tests_upgrading.BaseTestUpgrade import BaseTestUpgrade


class TestFlashBootloader(BaseTestGeneral):
    @classmethod
    def setup_class(cls, **kwargs):
        # Make sure USB is disconnected
        mux = UsbMux()
        mux.disconnect()
        super(TestFlashBootloader, cls).setup_class()
        BaseTestUpgrade.rewrite_bootloader()
        cls.restart_uut()

    def test_smoke_command_list(self):
        """This is smoke test one.

        Simple command list call"""
        self.logging.info(
            '*** Test Start: Basic smoke Test, Console Command List Response')

        cmd = self.get_uut_commands_list()
        self.logging.info(cmd)
        output = BaseTestCase.wait_for_serial_output(
            wait_for_value=SPECTRO_COMMAND_COMPLETE,
            timeout=5,
            test_step=False,
            wrapped_command=cmd
        )

        self.logging.info(output)
        assert LIST_COMMAND_ACCEPTED in str(output), "test_smoke_command_list: failed"

    def test_smoke_read_version(self):
        """Confirm that a version can be read form the device.

        """
        self.logging.info(
            '*** Test Start: Basic smoke Test, Version Command Response')

        output = BaseTestCase.wait_for_serial_output(
            wait_for_value='CPLD_VER',
            timeout=5,
            test_step=False,
            wrapped_command=self.get_version,
            verbose=False
        )
        self.logging.info(output)
        assert 'CPLD_VER' in str(output), "test_smoke_read_version: failed"
