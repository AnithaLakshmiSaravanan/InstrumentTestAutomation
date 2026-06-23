"""
Created on 24 February 2020

@author: RIH

Check API implementation for FMIX command

"""

from __future__ import absolute_import

from framework.application import application
from tests_api.base_api_cmd import BaseClassApi

DEFAULT_TEST_TIMEOUT_SEC = 60

class BaseApiFmix(BaseClassApi):
    
    def send_raw_ins_serial_cmd(self, cmd_str_with_args, expected_string):
        """Send semicolon separated sequence of serial commands to instrument """
        cmd_list = cmd_str_with_args.split(';')
        for cmd in cmd_list:
            status = self.wait_for_serial_output(
                expected_string,
                wrapped_command="ins " + cmd,
                test_step=False,
                timeout=180
            )
            assert status

    def setup_initial_fluid_position_fmix(self):
            self.logging.info("OPENING DOOR!")
            self._open_the_door(wait_for_a_response=False)

            self.logging.info("INSERTING_STRIP!")
            self.wait_for_serial_output("NAME:XMSG_STRIP_DETECTED", timeout=10, test_step=True,
                                        wrapped_command=self.strip.insert_strip())

            self.sleep(1)

            self.send_raw_ins_serial_cmd(
                "SPST 2 1 3.0 3.1; SPST 3 1 3.0 3.1; SPST 4 1 3.0 3.1; SPST 5 1 3.0 3.1; \
                SPST 6 1 3.0 3.1; SPST 7 1 3.0 3.1; SPST 8 1 3.0 3.1; SPST 9 1 3.0 3.1; \
                SPST 10 1 3.0 3.1; SPST 11 1 3.0 3.1; SPST 12 1 3.0 3.1; SPST 13 1 3.0 3.1",
                "OK_STATUS")
            self.send_raw_ins_serial_cmd("pv 1 0 60; pv 2 0 60; pv 4 0 60; pv 8 0 60", "OK_COMMAND_ACCEPTED")
            self.send_raw_ins_serial_cmd("delay 500", "NAME:XMSG_COMMAND_COMPLETE")
            self.send_raw_ins_serial_cmd("fmov 15 0", "FMOVE_CMPLT")
            self.sleep(0.9)
            self.send_raw_ins_serial_cmd("fmov 15 1 0.2 200", "STATUS:OK_COMMAND_ACCEPTED")

            # Release needs to be done following successful fluid move completes
            self.wait_for_serial_output("NAME:XMSG_EC_A1_BLDR_DOWN", timeout=10, test_step=True,
                                        wrapped_command=self.strip.set_bladder_down("CH1_BLADDER"))
            self.wait_for_serial_output("NAME:XMSG_EC_B2_BLDR_DOWN", timeout=10, test_step=True,
                                        wrapped_command=self.strip.set_bladder_down("CH2_BLADDER"))
            self.wait_for_serial_output("NAME:XMSG_EC_A3_BLDR_DOWN", timeout=10, test_step=True,
                                        wrapped_command=self.strip.set_bladder_down("CH3_BLADDER"))
            self.wait_for_serial_output("NAME:XMSG_EC_B4_BLDR_DOWN", timeout=10, test_step=True,
                                        wrapped_command=self.strip.set_bladder_down("CH4_BLADDER"))

            self.strip.clear_bladder_down("CH1_BLADDER")
            self.strip.clear_bladder_down("CH2_BLADDER")
            self.strip.clear_bladder_down("CH3_BLADDER")
            self.strip.clear_bladder_down("CH4_BLADDER")

            self.send_raw_ins_serial_cmd("delay 500", "NAME:XMSG_COMMAND_COMPLETE")
            self.send_raw_ins_serial_cmd("fill 120", "STATUS:OK_COMMAND_ACCEPTED")

            self.wait_for_serial_output("NAME:XMSG_SAMPLE_DETECTED", timeout=10, test_step=True,
                                        wrapped_command=self.strip.add_sample())

            self._close_the_door(wait_for="NAME:XMSG_DOOR_CLOSED")

            self.send_raw_ins_serial_cmd("fmov 15 2 0.95 120 1 0.05", "STATUS:OK_COMMAND_ACCEPTED")

            self.wait_for_serial_output("", timeout=2, test_step=True,
                                        wrapped_command=self.strip.set_fluid_channel_and_position(1, 0))
            self.wait_for_serial_output("", timeout=2, test_step=True,
                                        wrapped_command=self.strip.set_fluid_channel_and_position(2, 0))
            self.wait_for_serial_output("", timeout=2, test_step=True,
                                        wrapped_command=self.strip.set_fluid_channel_and_position(3, 0))
            self.wait_for_serial_output("XMSG_COMMAND_COMPLETE", timeout=10, test_step=True,
                                        wrapped_command=self.strip.set_fluid_channel_and_position(4, 0))

            self.send_raw_ins_serial_cmd("delay 2500", "NAME:XMSG_COMMAND_COMPLETE")

            self.send_raw_ins_serial_cmd("fmov 15 3 0.95 120 1 0.05", "STATUS:OK_COMMAND_ACCEPTED")

            self.wait_for_serial_output("", timeout=2, test_step=True,
                                        wrapped_command=self.strip.set_fluid_channel_and_position(1, 1))
            self.wait_for_serial_output("", timeout=2, test_step=True,
                                        wrapped_command=self.strip.set_fluid_channel_and_position(2, 1))
            self.wait_for_serial_output("", timeout=2, test_step=True,
                                        wrapped_command=self.strip.set_fluid_channel_and_position(3, 1))
            self.wait_for_serial_output("XMSG_COMMAND_COMPLETE", timeout=30, test_step=True,
                                        wrapped_command=self.strip.set_fluid_channel_and_position(4, 1))

            self.send_raw_ins_serial_cmd("delay 2500", "NAME:XMSG_COMMAND_COMPLETE")


    def check_cmd_fmix(self, _test_purpose, test_condition, cmd_args, expected_string, max_test_timeout_sec):

        self.log_start(_test_purpose)
        # Execute preconditions
        if test_condition != "omit_precondition":
            self.setup_initial_fluid_position_fmix()

        # Execute command under test
        output = self.wait_for_serial_output(
            expected_string,
            wrapped_command=application.fluid_mix(*cmd_args),
            test_step=False,
            timeout=max_test_timeout_sec
        )

        assert expected_string in output
        self.log_complete()
