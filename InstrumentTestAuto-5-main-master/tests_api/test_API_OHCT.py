"""
Testing OHCT API command
Created on 16 Nov 2022
@author: SDL
"""
from __future__ import absolute_import
from parameterized import parameterized
from framework.immuno.base_test_immuno import BaseTestImmuno
from framework.immuno.immuno_constants import ERROR_BAD_ARGS, OHCTMOV_COMMAND_ACCEPTED
from framework.application.application import read_photodiode
from framework.assay_general.constants import MEAS_STATE_IDLE

# Define positive tests which use static parameters
test_params = [
    # default/optional values (0-1)
    ("default values entered",('1', '2000', '0', '255', '0'),  OHCTMOV_COMMAND_ACCEPTED, 10),
    ("default values not entered",('', '', '', '', ''),  OHCTMOV_COMMAND_ACCEPTED, 10),

    # Excitation LED (2-5))
    ("excitation led no illumination",('0', '2000', '0', '255', '0'),  OHCTMOV_COMMAND_ACCEPTED, 10),
    ("excitation led cyan",('1', '2000', '0', '255', '0'),  OHCTMOV_COMMAND_ACCEPTED, 10),
    ("excitation led infra red",('2', '2000', '0', '255', '0'),  OHCTMOV_COMMAND_ACCEPTED, 10),
    ("excitation led out of range",('3', '2000', '0', '255', '0'),  ERROR_BAD_ARGS, 10),

    # Array index (6-12)
    ("V5P2-SSYSREQ-15215: Array index Dark Current, no sample",('1', '2000', '0', '255', '0'),  OHCTMOV_COMMAND_ACCEPTED, 30),
    ("V5P2-SSYSREQ-15215: Array index Cyan, No Sample",('1', '2000', '1', '255', '0'),  OHCTMOV_COMMAND_ACCEPTED, 30),
    ("V5P2-SSYSREQ-15215: Array index IR No sample",('1', '2000', '2', '255', '0'),  OHCTMOV_COMMAND_ACCEPTED, 30),
    ("V5P2-SSYSREQ-15215: Array index Dark Current, Sample Applied",('1', '2000', '3', '255', '0'),  OHCTMOV_COMMAND_ACCEPTED, 30),
    ("V5P2-SSYSREQ-15215: Array index Cyan, Sample Applied",('1', '2000', '4', '255', '0'),  OHCTMOV_COMMAND_ACCEPTED, 30),
    ("V5P2-SSYSREQ-15215: Array index IR Sample Applied",('1', '2000', '5', '255', '0'),  OHCTMOV_COMMAND_ACCEPTED, 30),
    ("V5P2-SSYSREQ-15215: Array index out of range",('1', '2000', '6', '255', '0'),  ERROR_BAD_ARGS, 30),

    # digipot (13-16)
    ("V5P2-SSYSREQ-15218: digipot brightest",('1', '2000', '0', '0', '0'),  OHCTMOV_COMMAND_ACCEPTED, 10),
    ("V5P2-SSYSREQ-15218: digipot dimmest",('1', '2000', '0', '63', '0'),  OHCTMOV_COMMAND_ACCEPTED, 10),
    ("V5P2-SSYSREQ-15218: digipot exceed dimmest",('1', '2000', '0', '64', '0'),  ERROR_BAD_ARGS, 10),
    ("V5P2-SSYSREQ-15218: digipot below default from eeprom",('1', '2000', '0', '254', '0'),  ERROR_BAD_ARGS, 10),
    ("V5P2-SSYSREQ-15217: digipot below default from eeprom",('1', '2000', '0', '255', '0'),  OHCTMOV_COMMAND_ACCEPTED, 10),

    # self-test (17-18)
    ("V5P2-SSYSREQ-15221: self-test defaults to off",('1', '2000', '1', '255', ''),  OHCTMOV_COMMAND_ACCEPTED, 30),
    ("V5P2-SSYSREQ-15219: self-test defaults to off",('1', '2000', '1', '255', '1'),  OHCTMOV_COMMAND_ACCEPTED, 30),

    # Excitation Time (19-21)
    ("V5P2-SSYSREQ-15213: Minimum excitation time", ('1', '0', '0', '255', '0'), OHCTMOV_COMMAND_ACCEPTED, 10),
    ("V5P2-SSYSREQ-15213: Maximum excitation time", ('1', '60000', '0', '255', '0'), OHCTMOV_COMMAND_ACCEPTED, 70),
    ("V5P2-SSYSREQ-15213: excitation time out of range", ('1', '60001', '0', '255', '0'), ERROR_BAD_ARGS, 70),
]

class TestApiOhct(BaseTestImmuno):
    """Test to verify API command OHCT IST-602
    """

    @parameterized.expand(test_params)
    def test_ohct(self, _test_purpose, cmd_args, expected_string, max_test_timeout_sec):
        '''Testing OHCT
        '''

        self.logging.info('TEST START: {}'.format(_test_purpose))
        # wait for system ready
        self.wait_for_serial_output(wait_for_value=MEAS_STATE_IDLE,
                                    timeout=30,
                                    test_step=True,)
        self.sleep(3)

        # run ohct measurement
        cmd = read_photodiode(*cmd_args)
        self.wait_for_serial_output(wait_for_value=expected_string,
                                    timeout=max_test_timeout_sec,
                                    test_step=True,
                                    wrapped_command=cmd)

        # wait for system ready
        self.wait_for_serial_output(wait_for_value=MEAS_STATE_IDLE,
                                    timeout=30,
                                    test_step=True, )

        self.logging.info('TEST END: {}'.format(_test_purpose))
