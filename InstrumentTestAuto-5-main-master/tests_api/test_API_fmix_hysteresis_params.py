'''
Created on 11 June 2020

@author: RIH

Check API implementation for FMIX_HYSTERESIS_PARAMS command

'''

from __future__ import absolute_import
import re
from parameterized import parameterized
from framework.application import application
from tests_api.base_api_cmd import BaseClassApi

DEFAULT_TEST_TIMEOUT_SEC = 60
DEBUG_PARAM_STRINGS = ['rampSpeedMultiplier', 'hysteresisPosition', 'hysteresisIncrement', 'hysteresisDecrement']


def generate_all_tests():
    '''
        returns a list of tuples.
        Each Tuple represents the parameters for a single test run
    '''
    all_test_params = []

    ''' 
     (  test_purpose,  
        test_condition,   cmd1_args,   expected_resp1,
        cmd2_args,   expected_resp2,   max_timeout )
    '''
    # Define positive tests which use static parameters
    all_test_params.extend([
        (   "happy path valid fluid mix hysteresis params with minimum ramp speed multiplier",
            "",   ("0.1",),   "STATUS:OK_STATUS",
            ("3", "1", "0.1", "300", "1", "3"),   "NAME:XMSG_COMMAND_COMPLETE",   DEFAULT_TEST_TIMEOUT_SEC ),

        (   "happy path valid fluid mix hysteresis params with maximum ramp speed multiplier",
            "",   ("10",),   "STATUS:OK_STATUS",
            ("3", "1", "0.1", "300", "1", "3"),   "NAME:XMSG_COMMAND_COMPLETE",   DEFAULT_TEST_TIMEOUT_SEC ),

        (   "happy path valid fluid mix hysteresis params with optional hysteresisPosition minimum value",
            "",   ("10", "0.1"),   "STATUS:OK_STATUS",
            ("3", "1", "0.1", "300", "1", "3"),   "NAME:XMSG_COMMAND_COMPLETE",   DEFAULT_TEST_TIMEOUT_SEC ),

        (   "happy path valid fluid mix hysteresis params with optional hysteresisPosition maximum value",
            "",   ("10", "10"),   "STATUS:OK_STATUS",
            ("3", "1", "0.1", "300", "1", "3"),   "NAME:XMSG_COMMAND_COMPLETE",   DEFAULT_TEST_TIMEOUT_SEC ),

        (   "happy path valid fluid mix hysteresis params with optional hysteresisIncrement minimum value",
            "",   ("10", "10", "0.1"),   "STATUS:OK_STATUS",
            ("3", "1", "0.1", "300", "1", "3"),   "NAME:XMSG_COMMAND_COMPLETE",   DEFAULT_TEST_TIMEOUT_SEC ),

        (   "happy path valid fluid mix hysteresis params with optional hysteresisIncrement maximum value",
            "",   ("10", "10", "10"),   "STATUS:OK_STATUS",
            ("3", "1", "0.1", "300", "1", "3"),   "NAME:XMSG_COMMAND_COMPLETE",   DEFAULT_TEST_TIMEOUT_SEC ),

        (   "happy path valid fluid mix hysteresis params with optional hysteresisDecrement minimum value",
            "",   ("10", "10", "10", "0.1"),   "STATUS:OK_STATUS",
            ("3", "1", "0.1", "300", "1", "3"),   "NAME:XMSG_COMMAND_COMPLETE",   DEFAULT_TEST_TIMEOUT_SEC ),

        (   "happy path valid fluid mix hysteresis params with optional hysteresisDecrement maximum value",
            "",   ("10", "10", "10", "10"),   "STATUS:OK_STATUS",
            ("3", "1", "0.1", "300", "1", "3"),   "NAME:XMSG_COMMAND_COMPLETE",   DEFAULT_TEST_TIMEOUT_SEC )
    ])

    # Define negative tests
    all_test_params.extend([
        (   "invalid mandatory parameter missing",
            "expect_error",   (""),   "ERROR_BAD_ARGS",
            ("3", "1", "0.1", "300", "1", "3"),   "NAME:XMSG_COMMAND_COMPLETE",   DEFAULT_TEST_TIMEOUT_SEC ),

        (   "invalid ramp speed multiplier below minimum",
            "expect_error",   ("0",),   "ERROR_BAD_ARGS",
            ("3", "1", "0.1", "300", "1", "3"),   "NAME:XMSG_COMMAND_COMPLETE",   DEFAULT_TEST_TIMEOUT_SEC ),

        (   "invalid ramp speed multiplier above maximum",
            "expect_error",   ("11",),   "ERROR_BAD_ARGS",
            ("3", "1", "0.1", "300", "1", "3"),   "NAME:XMSG_COMMAND_COMPLETE",   DEFAULT_TEST_TIMEOUT_SEC ),

        (   "invalid ramp hysteresisPosition below minimum",
            "expect_error",   ("0.1", "0"),   "ERROR_BAD_ARGS",
            ("3", "1", "0.1", "300", "1", "3"),   "NAME:XMSG_COMMAND_COMPLETE",   DEFAULT_TEST_TIMEOUT_SEC ),

        (   "invalid ramp hysteresisPosition above maximum",
            "expect_error",   ("0.1", "11"),   "ERROR_BAD_ARGS",
            ("3", "1", "0.1", "300", "1", "3"),   "NAME:XMSG_COMMAND_COMPLETE",   DEFAULT_TEST_TIMEOUT_SEC ),

        (   "invalid ramp hysteresisIncrement below minimum",
            "expect_error",   ("0.1", "10", "0"),   "ERROR_BAD_ARGS",
            ("3", "1", "0.1", "300", "1", "3"),   "NAME:XMSG_COMMAND_COMPLETE",   DEFAULT_TEST_TIMEOUT_SEC ),

        (   "invalid ramp hysteresisIncrement above maximum",
            "expect_error",   ("0.1", "10", "11"),   "ERROR_BAD_ARGS",
            ("3", "1", "0.1", "300", "1", "3"),   "NAME:XMSG_COMMAND_COMPLETE",   DEFAULT_TEST_TIMEOUT_SEC ),

        (   "invalid ramp hysteresisDecrement below minimum",
            "expect_error",   ("0.1", "10", "10", "0"),   "ERROR_BAD_ARGS",
            ("3", "1", "0.1", "300", "1", "3"),   "NAME:XMSG_COMMAND_COMPLETE",   DEFAULT_TEST_TIMEOUT_SEC ),

        (   "invalid ramp hysteresisDecrement above maximum",
            "expect_error",   ("0.1", "10", "10", "11"),   "ERROR_BAD_ARGS",
            ("3", "1", "0.1", "300", "1", "3"),   "NAME:XMSG_COMMAND_COMPLETE",   DEFAULT_TEST_TIMEOUT_SEC )
    ])

    return all_test_params


class TestApiFmixHysteresisParams(BaseClassApi):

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

    def setup_initial_fluid_position(self):
        self.logging.debug("OPENING DOOR!")
        self._open_the_door(wait_for_a_response=False)

        self.logging.debug("INSERTING_STRIP!")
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


    @parameterized.expand(generate_all_tests())
    def test_cmd_fmix_hysteresis_params(self, _test_purpose, test_condition, cmd1_args, expected_cmd1_response_str,
                                        cmd2_args, expected_cmd2_response_str, max_test_timeout_sec):

        skip_fmov_param_usage_check = False

        # Execute preconditions
        if test_condition != "omit_precondition":
            skip_fmov_param_usage_check = True
            self.setup_initial_fluid_position()
        elif test_condition != "expect_error":
            skip_fmov_param_usage_check = True

        # Construct argument string
        cmd_args_string = ''
        for arg in cmd1_args:
            if arg:
                cmd_args_string += ' ' + str(arg)

        self.logging.info('TEST STEP: send the command under test')
        output1 = self.wait_for_serial_output(
            expected_cmd1_response_str,
            wrapped_command='INS FMIX_HYSTERESIS_PARAMS' + cmd_args_string,
            test_step=False,
            error_condition="",
            timeout=5
        )

        assert expected_cmd1_response_str in output1

        # Execute postcondition (FMIX command)
        output2 = self.wait_for_serial_output(
            expected_cmd2_response_str,
            wrapped_command=application.fluid_mix(*cmd2_args),
            test_step=False,
            timeout=max_test_timeout_sec
        )

        assert expected_cmd2_response_str in output2

        # Check FMIX_HYSTERESIS_PARAMS are being used by FMIX. Only check if previous command was successful
        if not skip_fmov_param_usage_check:
            for index, arg in enumerate(cmd1_args):
                pattern = r".*" + DEBUG_PARAM_STRINGS[index] + r"\=(\d+\.\d+).*"
                value_in_use = None
                m = re.match(pattern, output2, flags=re.DOTALL)
                if m:
                    value_in_use = float(m.group(1))

                value_expected = float(arg)
                assert value_in_use == value_expected, 'ERROR: FMIX command not using parameter set by previous ' \
                                            'FMIX_HYSTERESIS_PARAMS command'

