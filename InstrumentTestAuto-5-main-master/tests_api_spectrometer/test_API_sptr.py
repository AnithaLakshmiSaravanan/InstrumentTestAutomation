"""
Testing SPTR API command
Created on 29 Nov 2022
@author: SDL
"""
from __future__ import absolute_import
from framework.application.application import spectrometer_head_move, spectrometer_head_relative_move
from framework.immuno.base_test_immuno import BaseTestImmuno
from framework.immuno.immuno_constants import XMSG_COMMAND_COMPLETE

# Define positive tests which use static parameters
test_params = [
    # default/optional values (0-1)
    ("V5P2-SSYSREQ-15337: default values entered", (100, 1000),  XMSG_COMMAND_COMPLETE, 10, False),
    ("V5P2-SSYSREQ-15341: all mandatory values entered", (100, ''),  XMSG_COMMAND_COMPLETE, 10, False),
    ("V5P2-SSYSREQ-15338: no values entered", ('', ''),  XMSG_COMMAND_COMPLETE, 10, False),

    # pos (-150 to +4400)
    ("V5P2-SSYSREQ-15338: happy path move nothing", (0, ''),  XMSG_COMMAND_COMPLETE, 10, True),
    ("V5P2-SSYSREQ-15338: happy path: move positive position (4400)", (4400, ''),  XMSG_COMMAND_COMPLETE, 10, True),
    ("V5P2-SSYSREQ-15338: happy path: move negative position (-150)", (-150, ''),  XMSG_COMMAND_COMPLETE, 10, True),
    ("V5P2-SSYSREQ-15339: happy path: max positive range (4550)", (4550, ''),  XMSG_COMMAND_COMPLETE, 10, False),
    ("V5P2-SSYSREQ-15339: happy path: max negative range (-4550)", (-4550, ''),  XMSG_COMMAND_COMPLETE, 10, False),
    ("V5P2-SSYSREQ-15338: happy path: move forward (1500)", (1500, ''),  XMSG_COMMAND_COMPLETE, 10, True), 
    ("V5P2-SSYSREQ-15338: happy path: move back (-150)", (-150, ''),  XMSG_COMMAND_COMPLETE, 10, False),
    ("V5P2-SSYSREQ-15339: unhappy path: too far away position (4401)", (4401, ''),  "ERROR_MOTOR_BAD_POSITION", 10, True), 
    ("V5P2-SSYSREQ-15339: unhappy path: too far away position (-151)", (-151, ''),  "ERROR_MOTOR_BAD_POSITION", 10, True), 

    # movement speed (0-2000) #default 1000
    ("V5P2-SSYSREQ-15340: happy path: min speed", (4150, 0),  XMSG_COMMAND_COMPLETE, 10, False),
    ("V5P2-SSYSREQ-15340: happy path: max speed", (0, 2000),  XMSG_COMMAND_COMPLETE, 10, False), 
    ("V5P2-SSYSREQ-15340: unhappy path: too fast (4151)", (4150, 2001),  "ERROR_MOTOR_SPEED", 10, True), 

]

class TestApiSpst(BaseTestImmuno):
    """Test to verify API command SPTR IST-590
    """

    def test_sptr(self):

        for _test_purpose, cmd_args, expected_string, max_test_timeout_sec, home in test_params:
            self.logging.info('TEST START: {}'.format(_test_purpose))
            if home:
                # Move spectrometer head home
                self.logging.info('INFO: Move spectrometer head home')
                cmd = spectrometer_head_move(0)
                self.wait_for_serial_output(wait_for_value='XMSG_COMMAND_COMPLETE',
                                            timeout=max_test_timeout_sec,
                                            test_step=True,
                                            wrapped_command=cmd)

            # run sptr movement
            cmd = spectrometer_head_relative_move(*cmd_args)
            self.wait_for_serial_output(wait_for_value=expected_string,
                                        timeout=max_test_timeout_sec,
                                        test_step=True,
                                        wrapped_command=cmd)

            self.logging.info('TEST END: {}'.format(_test_purpose))
