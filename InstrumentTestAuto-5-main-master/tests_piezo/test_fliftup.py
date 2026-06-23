from __future__ import absolute_import
import re

from framework.assay_general.base_test_general import BaseTestGeneral
from framework.test.base_constants import XMSG_COMMAND_COMPLETE, OK_STATUS

REGEXP_FLUIDIC_POS = r'FLUIDIC STATE \(FLUID_CHANNEL (\d)\): current pos=(\d+)'


class TestFliftup(BaseTestGeneral):

    @staticmethod
    def check_all_positions(log, pos_to_check):
        """
        Check fluidic logging that all channels have the correct position
        @param log: str: the logging
        @param pos_to_check: the position to check for
        @return: None
        """
        positions = dict(re.findall(REGEXP_FLUIDIC_POS, str(log)))
        for channel in ['1', '2', '3', '4']:
            assert positions[channel] == pos_to_check, (
                "Expected channel {} to be in position {}".format(channel, pos_to_check))

    def test_fliftup(self):
        self.log_start("Fliftup bladder down: check fluidic position")

        # Simulate open doro and insert strip
        self._open_the_door(wait_for_a_response=False)
        self._insert_a_strip("XMSG_STRIP_DETECTED")
        self.wait_for_serial_output(XMSG_COMMAND_COMPLETE)

        # Enable FLuidic logging
        self.wait_for_serial_output(OK_STATUS, wrapped_command="INS FLLOG 96")

        # Move to position 0 and check position
        log = self.wait_for_serial_output(XMSG_COMMAND_COMPLETE,
                                          wrapped_command="INS FMOV 15 0",
                                          test_step=True,
                                          timeout=30)
        self.check_all_positions(log, '0')

        # Move to position 1, simulate bladder down, and check position
        self.wait_for_serial_output("OK_COMMAND_ACCEPTED",
                                    wrapped_command="INS FMOV 15 1",
                                    test_step=True)
        self._set_bladder_down(0)
        self._set_bladder_down(1)
        self._set_bladder_down(2)
        self._set_bladder_down(3)
        log = self.wait_for_serial_output(XMSG_COMMAND_COMPLETE,
                                          test_step=True,
                                          timeout=30)
        self.check_all_positions(log, '1')

        # Liftup move, simulate bladder release, and check position
        self.wait_for_serial_output("OK_COMMAND_ACCEPTED",
                                    wrapped_command="INS FLIFTUP 15",
                                    test_step=True)
        self._clear_bladder_down_all_channels(bladder_up_delay=0.5)
        log = self.wait_for_serial_output(XMSG_COMMAND_COMPLETE,
                                          test_step=True,
                                          timeout=30)
        self.check_all_positions(log, '1')

        self.log_complete()
