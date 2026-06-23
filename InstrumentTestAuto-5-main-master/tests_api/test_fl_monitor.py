# FL_MONITOR
# V5P2-SSYSREQ-15321 The command to monitor fluid position shall have a parameter to specify the channels of interest.
# V5P2-SSYSREQ-15320 The software shall provide a command to trigger passive monitoring of the fluid position after a
#                    fluid movement completes.
# V5P2-SSYSREQ-15322 Cannot Disable Fluid Monitoring Until Completion of Test or End Command
# V5P2-SSYSREQ-15323 The software shall measure the contact which the last movement instruction finished at and those
#                    which are indicated as higher positions, when the software is monitoring fluid position.
# V5P2-SSYSREQ-15324 The software shall report an error and abort the test if the status of any contact changes whilst
#                    monitoring the fluid position.
# V5P2-SSYSREQ-15325 The command to monitor fluid position shall have a parameter to enable and disable monitoring.
# V5P2-SSYSREQ-15326 The fluid monitoring command shall operate in the background until the test terminates, or until
#                    disabled.

from __future__ import absolute_import
from framework.assay_general.constants import ERROR_BREACH
from framework.immuno.base_test_immuno import BaseTestImmuno
from framework.immuno.immuno_constants import FLUID_POSITION_3, FLUID_POSITION_4, FLUID_POSITION_2
from framework.test.base_constants import OK_STATUS, XMSG_COMMAND_COMPLETE, OK_COMMAND_ACCEPTED

SETUP = """
SCONFIG 0
SPST 2 1 2.0 2.1
SPST 3 1 2.0 2.1
SPST 4 1 2.0 2.1
SPST 5 1 2.0 2.1
SPST 6 1 2.0 2.1
SPST 7 1 2.0 2.1
SPST 8 1 2.0 2.1
SPST 9 1 2.0 2.1
SPST 10 1 2.0 2.1
SPST 11 1 2.0 2.1
SPST 12 1 2.0 2.1
SPST 13 1 2.0 2.1
""".strip().splitlines()


class TestFlMonitor(BaseTestImmuno):

    @classmethod
    def setup_class(cls, **kwargs):
        # We're doing this in the setup instead
        pass

    def setup(self):
        super(TestFlMonitor, self).setup_class()
        super().setup()
        for setup_line in SETUP:
            self.wait_for_serial_output(OK_STATUS, wrapped_command="INS " + setup_line)

    def fl_monitor(self, channel_bitfield, enable_not_disable):
        cmd = "INS FL_MONITOR {} {}".format(channel_bitfield, enable_not_disable)
        return self.wait_for_serial_output(OK_STATUS, wrapped_command=cmd, test_step=True)

    def simulate_strip_and_sample(self, channel):
        self.logging.info("Simulate strip insertion, sample application and bladder down")
        self.wait_for_serial_output(XMSG_COMMAND_COMPLETE, wrapped_command="INS FMOV 15 0")
        self._open_the_door()
        self._insert_a_strip("XMSG_STRIP_DETECTED")
        self.wait_for_serial_output(OK_COMMAND_ACCEPTED, wrapped_command="INS FMOV {} 1 60".format(channel))
        self.strip.set_bladder_down("CH{}_BLADDER".format(channel))
        self.wait_for_serial_output(XMSG_COMMAND_COMPLETE)
        self.strip.add_sample()

    def simulate_breach(self, expect_breach=ERROR_BREACH):
        self.logging.info("Simulate fluid movements of breach")
        self._move_fluid_in_all_channels_to_position(FLUID_POSITION_2, wait_for=None)
        self.sleep(2)
        self._move_fluid_in_all_channels_to_position(FLUID_POSITION_3, wait_for=None)
        self.sleep(2)
        self._move_fluid_in_all_channels_to_position(FLUID_POSITION_4, wait_for=expect_breach)

    def test_fl_monitor_enabled(self):
        self.log_start("FL_MONITOR API command enabled")

        self.simulate_strip_and_sample(2)
        self.fl_monitor(2, 1)
        self.wait_for_serial_output(OK_COMMAND_ACCEPTED, wrapped_command="INS FMOV 2 2 60 15 0 0")
        self.simulate_breach()

        self.log_complete()

    def test_fl_monitor_disabled(self):
        self.log_start("FL_MONITOR API command enabled, then disabled before breach")

        self.simulate_strip_and_sample(2)
        self.fl_monitor(2, 1)
        self.wait_for_serial_output(OK_COMMAND_ACCEPTED, wrapped_command="INS FMOV 2 2 60 15 0 0")
        self.fl_monitor(2, 0)
        self.simulate_breach(expect_breach=XMSG_COMMAND_COMPLETE)

        self.log_complete()
