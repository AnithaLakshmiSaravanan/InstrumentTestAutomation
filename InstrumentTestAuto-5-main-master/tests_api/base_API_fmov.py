"""
Created on 05 March 2020

@author: RIH

Check API implementation for FMOV command

"""

from __future__ import absolute_import

from tests_api.base_api_cmd import BaseClassApi

DEFAULT_TEST_TIMEOUT_SEC = 60

MIN_SIMULATED_TARGET_POSITION = 1
MAX_SIMULATED_TARGET_POSITION = 4

CH1_MASK = 1
CH2_MASK = CH1_MASK << 1
CH3_MASK = CH2_MASK << 1

FMOV_SPST_CMD_ARG = "SPST 2 1 3.0 3.1; SPST 3 1 3.0 3.1; SPST 4 1 3.0 3.1; SPST 5 1 3.0 3.1; " \
                    "SPST 6 1 3.0 3.1; SPST 7 1 3.0 3.1; SPST 8 1 3.0 3.1; SPST 9 1 3.0 3.1; " \
                    "SPST 10 1 3.0 3.1; SPST 11 1 3.0 3.1; SPST 12 1 3.0 3.1; SPST 13 1 3.0 3.1"

class BaseFMOVApiCmd(BaseClassApi):

    def check_cmd_fmov(self, _test_purpose, test_condition, cmd_args, move_type, expected_string, max_test_timeout_sec):
        self.log_start(_test_purpose)
        # Execute preconditions
        if test_condition != "omit_precondition":
            self.setup_initial_fluid_position(test_condition, cmd_str_with_args = FMOV_SPST_CMD_ARG)
            # Enable extra fluid logging, required for closed loop compensation only
            if move_type == 'CLOSED_LOOP_COMPENSATION':
                self.send_raw_ins_serial_cmd("FLLOG 96", "STATUS:OK_STATUS")

        self.sleep(1)

        # Simulate matching fluid move in test fixture for PRE-MOVE moves only (use same args as command)
        if move_type == 'SIMULATE_PREMOVE':
            self.logging.info("SIMULATE PRE-MOVE fluid to position: " + str(cmd_args[1]))
            self.simulate_fluid_move_set(*cmd_args)
            self.sleep(1)

        # Execute command under test
        self.logging.info("Execute command under test!")
        # Capture initial fluid move response, but do forward simulation (if required) immediately after
        initial_response = self.wait_for_serial_output(
            'RSP:',
            wrapped_command=self.application.fluid_move(*cmd_args),
            test_step=False,
            timeout=max_test_timeout_sec,
        )

        # Simulate matching fluid move in test fixture for FORWARD moves only (use same args as command)
        if move_type == 'FORWARD':
            self.logging.info("SIMULATE FORWARD fluid move to position: " + str(cmd_args[1]))
            self.sleep(0.5)
            self.simulate_fluid_move_set(*cmd_args)

        # Capture remainder of fluid move response
        additional_response = self.wait_for_serial_output(
            expected_string,
            test_step=False,
            timeout=max_test_timeout_sec
        )

        assert expected_string in ((initial_response or "") + (additional_response or ""))
        self.log_complete()
