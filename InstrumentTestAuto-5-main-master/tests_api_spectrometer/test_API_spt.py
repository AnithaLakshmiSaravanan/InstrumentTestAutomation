"""
Testing SPT API command
Created on 29 Nov 2022
@author: SDL
"""
from __future__ import absolute_import
from parameterized import parameterized
from framework.immuno.base_test_immuno import BaseTestCase
from framework.immuno.immuno_constants import XMSG_COMMAND_COMPLETE, ERROR_BAD_ARGS
from framework.application.application import spectrometer_head_move

# Define positive tests which use static parameters
test_params = [
    # default/optional values (0-1)
    ("V5P2-SSYSREQ-15335: default values entered", (100, 1000),  XMSG_COMMAND_COMPLETE, 10),
    ("V5P2-SSYSREQ-15341: all mandatory values entered", (100, ''),  XMSG_COMMAND_COMPLETE, 10),
    ("V5P2-SSYSREQ-15338: no values entered", ('', ''),  ERROR_BAD_ARGS, 10),

    # pos (-150-4400)
    ("V5P2-SSYSREQ-15336: happy path: home position (0)", (0, ''),  XMSG_COMMAND_COMPLETE, 10),
    ("V5P2-SSYSREQ-15336: happy path: in range position (4150)", (4150, ''),  XMSG_COMMAND_COMPLETE, 10),
    ("V5P2-SSYSREQ-15336: happy path: min position (-150)", (-150, ''),  XMSG_COMMAND_COMPLETE, 10),
    ("V5P2-SSYSREQ-15336: happy path: max position (4400)", (0, ''),  XMSG_COMMAND_COMPLETE, 10),
    ("V5P2-SSYSREQ-15336: unhappy path: too far away position (4401)", (4401, ''),  "ERROR_MOTOR_BAD_POSITION", 10), 
    ("V5P2-SSYSREQ-15336: unhappy path: too far negative position (-151)", (-151, ''),  "ERROR_MOTOR_BAD_POSITION", 10), 

    # movement speed (0-4150) #default 1000
    ("V5P2-SSYSREQ-15340: happy path: min speed", (4150, 0),  XMSG_COMMAND_COMPLETE, 10),
    ("V5P2-SSYSREQ-15340: happy path: max speed (2000) real", (4150, 2000),  XMSG_COMMAND_COMPLETE, 10), 
    ("V5P2-SSYSREQ-15340: unhappy path: too fast (2001) real", (4150, 2001),  "ERROR_MOTOR_SPEED", 10), 
    ("V5P2-SSYSREQ-15340: unhappy path: too slow (-1) requirement", (4150, -1),  "ERROR_MOTOR_SPEED", 10), 

]

class TestApiSpt(BaseTestCase):
    """Test to verify API command SPT IST-590
    """
    startup_log = None

    @classmethod
    def setup_class(cls, nfc_tag='', nfc_fail_hard=False, assay='immuno'):
        cls.startup_log = super(TestApiSpt, cls).setup_class()
        cls.startup_log = cls.startup_log.replace('\r', '').replace('\n', '')

    def test_home_called_on_startup(self):
        '''
        check that the spectrometer is moved home on startup
        '''

        self.logging.info('TEST START: {}'.format('V5P2-SSYSREQ-15330/V5P2-SSYSREQ-15334: HOME called on startup'))
        assert 'MOVING_HOME' in TestApiSpt.startup_log, 'MOVING_HOME not called during startup'
        self.logging.info('TEST END: {}'.format('HOME called on startup'))

    @parameterized.expand(test_params)
    def test_spt(self, _test_purpose, cmd_args, expected_string, max_test_timeout_sec):
        '''Testing SPT
        '''

        self.logging.info('TEST START: {}'.format(_test_purpose))

        # run spt movement
        cmd = spectrometer_head_move(*cmd_args)
        self.wait_for_serial_output(wait_for_value=expected_string,
                                    timeout=max_test_timeout_sec,
                                    test_step=True,
                                    wrapped_command=cmd)

        self.logging.info('TEST END: {}'.format(_test_purpose))
        # teardown for unhappy motor speed cases
        if(expected_string == 'ERROR_MOTOR_SPEED'):
            self.wait_for_serial_output(wait_for_value='XMSG_COMMAND_COMPLETE',
                                    timeout=max_test_timeout_sec,
                                    test_step=True,
                                    wrapped_command='INS SPH')
