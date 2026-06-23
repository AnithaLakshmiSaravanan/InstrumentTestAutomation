"""
Test the ST-LinkV2 is accessible and controllable via the rig.

@author: Dan Hagon

Created on 6 Sep 2018

Copyright 2019 Team Consulting.
"""

from __future__ import absolute_import
import re
import shlex
import subprocess
from subprocess import CalledProcessError

from framework.test.test import BaseTestCase
from framework.GPIO.servo_driver import set_OHCT_position
from framework.comms.threaded_serial_comms import _get_comms_thread


class TestStLinkV2(BaseTestCase):
    """Test the ST-LinkV2 is accessible and controllable via the rig."""

    def __init__(self):
        super(TestStLinkV2, self).__init__()

        # Expected format of dmesg log messages for enumeration of the ST-LinkV2.
        self.dmesg_regex = re.compile(r".*New USB device found, idVendor=0483, idProduct=3748.*")

        # Time to allow the power and USB subsystem to settle, in seconds.
        self.time_to_settle_sec = 1.


    @classmethod
    def setup_class(self):
        # Prevent dependence on meter starting up
        pass


    @classmethod
    def teardown_class(cls):
        _thread=_get_comms_thread()

        if _thread:
            cls.logging.info("{} : teardown_class() ------------------------".format(__name__))

            set_OHCT_position(1)
            cls.cleanup_serial()
            cls.logging.info( "teardown_class completed" )
        else:
            cls.logging.info( "teardown_class no Thread" )
 

    def grep_log(self, split_log):
        """Take a log as a string, split it and grep for the entries we're interestged in."""
        return [l for l in split_log.split('\n') if self.dmesg_regex.match(l)]


    def get_st_link__v2_log_entries(self):
        """Get all the dmesg log entries for the ST-LinkV2 USB device."""

        self.logging.debug("get_st_link__v2_log_entries()")

        # Note: this requires elevated permissions.
        raw_command = "sudo cat /var/log/syslog"
        self.logging.debug(raw_command)
        cmd = shlex.split(raw_command)

        try:
            cmd_output = subprocess.check_output(cmd)
            self.logging.debug("cmd_output: {}".format(cmd_output))
        except CalledProcessError as e:
            self.logging.error("Failed to read dmesg log: {}".format(e))
            raise e

        stlink_dmesg_entries = self.grep_log(cmd_output)
        self.logging.debug("stlink_dmesg_entries: {}".format(stlink_dmesg_entries))
        return stlink_dmesg_entries


    def test_dmesg_log_regex(self):
        """Test that the regex to grep the dmesg log finds the messages we expect."""

        # pylint: disable=line-too-long
        example_log = """Jun 14 11:34:51 slave-dev-d-64 kernel: [245580.565594] usb 1-1.2: Manufacturer: STMicroelectronics
Jun 14 11:34:51 slave-dev-d-64 systemd-udevd[13141]: failed to execute '/lib/udev/mtp-probe' 'mtp-probe /sys/devices/platform/soc/3f980000.usb/usb1/1-1/1-1.2 1 17': No such file or directory
Jun 14 11:35:04 slave-dev-d-64 kernel: [245594.220564] usb 1-1.2: USB disconnect, device number 17
Jun 14 11:35:07 slave-dev-d-64 kernel: [245596.562147] usb 1-1.2: new full-speed USB device number 18 using dwc_otg
Jun 14 11:35:07 slave-dev-d-64 kernel: [245596.695558] usb 1-1.2: New USB device found, idVendor=0483, idProduct=3748
Jun 14 11:35:07 slave-dev-d-64 kernel: [245596.695573] usb 1-1.2: New USB device strings: Mfr=1, Product=2, SerialNumber=3
Jun 14 11:35:07 slave-dev-d-64 kernel: [245596.695582] usb 1-1.2: Product: STM32 STLink
Jun 14 11:35:07 slave-dev-d-64 kernel: [245596.695591] usb 1-1.2: Manufacturer: STMicroelectronics
Jun 14 11:35:07 slave-dev-d-64 systemd-udevd[13150]: failed to execute '/lib/udev/mtp-probe' 'mtp-probe /sys/devices/platform/soc/3f980000.usb/usb1/1-1/1-1.2 1 18': No such file or directory
Jun 14 11:35:20 slave-dev-d-64 kernel: [245610.092554] usb 1-1.2: USB disconnect, device number 18
Jun 14 11:35:23 slave-dev-d-64 kernel: [245612.432160] usb 1-1.2: new full-speed USB device number 19 using dwc_otg
Jun 14 11:35:23 slave-dev-d-64 kernel: [245612.565560] usb 1-1.2: New USB device found, idVendor=0483, idProduct=3748
Jun 14 11:35:23 slave-dev-d-64 kernel: [245612.565574] usb 1-1.2: New USB device strings: Mfr=1, Product=2, SerialNumber=3
Jun 14 11:35:23 slave-dev-d-64 kernel: [245612.565583] usb 1-1.2: Product: STM32 STLink
Jun 14 11:35:23 slave-dev-d-64 kernel: [245612.565592] usb 1-1.2: Manufacturer: STMicroelectronics
Jun 14 11:35:23 slave-dev-d-64 systemd-udevd[13161]: failed to execute '/lib/udev/mtp-probe' 'mtp-probe /sys/devices/platform/soc/3f980000.usb/usb1/1-1/1-1.2 1 19': No such file or directory
Jun 14 12:17:01 slave-dev-d-64 CRON[13240]: (root) CMD (   cd / && run-parts --report /etc/cron.hourly)
Jun 14 12:55:55 slave-dev-d-64 systemd[1]: Starting Session c158 of user pi.
Jun 14 12:55:55 slave-dev-d-64 systemd[1]: Started Session c158 of user pi.
Jun 14 13:08:03 slave-dev-d-64 systemd[1]: Starting Session c159 of user pi."""

        stlink_dmesg_entries = self.grep_log(example_log)

        assert len(stlink_dmesg_entries) == 2, "Expected regex would find exactly 2 entries in the log."


    def test_st_link_v2_is_accessible_and_controllable(self):
        """ This tests the relay on the rig can cut and switch on power to the ST-LinkV2 which re-enumerates each time.
        """

        self.logging.info("Checking the logs")
        original_log_entries = self.get_st_link__v2_log_entries()

        self.logging.info("Reset the STM32")
        self.instrument.reset_stm32_programmer()
        self.sleep(self.time_to_settle_sec)
        final_log_entries = self.get_st_link__v2_log_entries()

        assert len(original_log_entries) + 1 == len(final_log_entries), \
            "Expected to see an additional dmesg log entry for the ST-LinkV2 after power-cycling USB." \
            "len(original_log_entries) = {}, len(final_log_entries) = {}".format(len(original_log_entries),
                                                                                 len(final_log_entries))
