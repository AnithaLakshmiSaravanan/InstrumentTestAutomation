from __future__ import absolute_import
from framework.assay_general.constants import XMSG_FMOVE_CMPLT, SEALWAIT_INDICATOR, ERROR_STRIP_SEAL_TIMEOUT
from framework.immuno.immuno_constants import ERROR_BAD_ARGS
from framework.test.base_constants import TEST_START, TEST_COMPLETE
from tests_api.base_api_cmd import BaseClassApi
from tests_api.base_API_fmov import FMOV_SPST_CMD_ARG

SEALWAIT_ERRORS = [ERROR_BAD_ARGS, "ERROR_OBJECT_NOT_READY", ERROR_STRIP_SEAL_TIMEOUT]


class TestApiSealWait(BaseClassApi):

    def test_sealwait_all_channels(self):
        self.logging.info(TEST_START + "SEALWAIT seals all channels")

        self.setup_initial_fluid_position(initial_position_args=("15", "2"), cmd_str_with_args=FMOV_SPST_CMD_ARG)

        cmd = "INS SEALWAIT 15 2 6000"

        self.wait_for_serial_output(wait_for_value=SEALWAIT_INDICATOR,
                                    error_condition=SEALWAIT_ERRORS,
                                    test_step=True,
                                    wrapped_command=cmd)

        self.wait_for_serial_output(wait_for_value=XMSG_FMOVE_CMPLT,
                                    test_step=True,
                                    wrapped_command=cmd)

        self.logging.info(TEST_COMPLETE + "SEALWAIT seals all channels")


    def test_sealwait_one_channels(self):
        self.logging.info(TEST_START + "SEALWAIT seals channel 1")

        self.setup_initial_fluid_position(initial_position_args=("1", "2"), cmd_str_with_args=FMOV_SPST_CMD_ARG)

        cmd = "INS SEALWAIT 1 2 6000"

        self.wait_for_serial_output(wait_for_value=SEALWAIT_INDICATOR,
                                    error_condition=SEALWAIT_ERRORS,
                                    test_step=True,
                                    wrapped_command=cmd)

        self.wait_for_serial_output(wait_for_value=XMSG_FMOVE_CMPLT,
                                    test_step=True,
                                    wrapped_command=cmd)

        self.logging.info(TEST_COMPLETE + "SEALWAIT seals channel 1")



    def test_sealwait_two_channels(self):
        self.logging.info(TEST_START + "SEALWAIT seals channels 1 & 2")

        self.setup_initial_fluid_position(initial_position_args=("3", "2"), cmd_str_with_args=FMOV_SPST_CMD_ARG)

        cmd = "INS SEALWAIT 3 2 6000"

        self.wait_for_serial_output(wait_for_value=SEALWAIT_INDICATOR,
                                    error_condition=SEALWAIT_ERRORS,
                                    test_step=True,
                                    wrapped_command=cmd)

        self.wait_for_serial_output(wait_for_value=XMSG_FMOVE_CMPLT,
                                    test_step=True,
                                    wrapped_command=cmd)

        self.logging.info(TEST_COMPLETE + "SEALWAIT seals channels 1 & 2")


    def test_sealwait_three_channels(self):
        self.logging.info(TEST_START + "SEALWAIT seals channels 1, 2 & 3")

        self.setup_initial_fluid_position(initial_position_args=("7", "2"), cmd_str_with_args=FMOV_SPST_CMD_ARG)

        cmd = "INS SEALWAIT 7 2 6000"

        self.wait_for_serial_output(wait_for_value=SEALWAIT_INDICATOR,
                                    error_condition=SEALWAIT_ERRORS,
                                    test_step=True,
                                    wrapped_command=cmd)

        self.wait_for_serial_output(wait_for_value=XMSG_FMOVE_CMPLT,
                                    test_step=True,
                                    wrapped_command=cmd)

        self.logging.info(TEST_COMPLETE + "SEALWAIT seals channels 1, 2 & 3")

    def test_sealwait_not_reach_position_position_1(self):
        self.logging.info(TEST_START + "SEALWAIT fluid does not reach seal position 1 in required time")

        # Test to determine that the fluid does not reach the seal position in required time

        self.setup_initial_fluid_position(initial_position_args=("15", "0"), cmd_str_with_args=FMOV_SPST_CMD_ARG)

        cmd = "INS SEALWAIT 15 1 6000"

        self.wait_for_serial_output(wait_for_value=ERROR_STRIP_SEAL_TIMEOUT,
                                    error_condition=[ERROR_BAD_ARGS, "ERROR_OBJECT_NOT_READY"],
                                    test_step=True,
                                    wrapped_command=cmd)

        self.logging.info(TEST_COMPLETE + "SEALWAIT fluid does not reach seal position 1 in required time")


    def test_sealwait_not_reach_position_2(self):
        self.logging.info(TEST_START + "SEALWAIT fluid does not reach seal position 2 in required time")

        # Test to determine that the fluid does not reach the seal position in required time

        self.setup_initial_fluid_position(initial_position_args=("15", "1"), cmd_str_with_args=FMOV_SPST_CMD_ARG)

        cmd = "INS SEALWAIT 15 2 6000"

        self.wait_for_serial_output(wait_for_value=ERROR_STRIP_SEAL_TIMEOUT,
                                    error_condition=[ERROR_BAD_ARGS, "ERROR_OBJECT_NOT_READY"],
                                    test_step=True,
                                    wrapped_command=cmd)

        self.logging.info(TEST_COMPLETE + "SEALWAIT fluid does not reach seal position 2 in required time")


    def test_sealwait_not_reach_position_3(self):
        self.logging.info(TEST_START + "SEALWAIT fluid does not reach seal position 3 in required time")
        # Test to determine that the fluid does not reach the seal position in required time

        self.setup_initial_fluid_position(initial_position_args=("15", "2"), cmd_str_with_args=FMOV_SPST_CMD_ARG)

        cmd = "INS SEALWAIT 15 3 6000"

        self.wait_for_serial_output(wait_for_value=ERROR_STRIP_SEAL_TIMEOUT,
                                    error_condition=[ERROR_BAD_ARGS, "ERROR_OBJECT_NOT_READY"],
                                    test_step=True,
                                    wrapped_command=cmd)

        self.logging.info(TEST_COMPLETE + "SEALWAIT fluid does not reach seal position 3 in required time")


    def test_sealwait_not_reach_position_4(self):
        self.logging.info(TEST_START + "SEALWAIT fluid does not reach seal position 4 in required time")

        # Test to determine that the fluid does not reach the seal position in required time

        self.setup_initial_fluid_position(initial_position_args=("15", "3"), cmd_str_with_args=FMOV_SPST_CMD_ARG)

        cmd = "INS SEALWAIT 15 4 6000"

        self.wait_for_serial_output(wait_for_value=ERROR_STRIP_SEAL_TIMEOUT,
                                    error_condition=[ERROR_BAD_ARGS, "ERROR_OBJECT_NOT_READY"],
                                    test_step=True,
                                    wrapped_command=cmd)

        self.logging.info(TEST_COMPLETE + "SEALWAIT fluid does not reach seal position 4 in required time")


    def test_sealwait_fluid_timeout(self):
        self.logging.info(TEST_START + "SEALWAIT fluid does not reach seal position in 1ms")

        self.setup_initial_fluid_position(initial_position_args=("15", "3"), cmd_str_with_args=FMOV_SPST_CMD_ARG)

        cmd = "INS SEALWAIT 15 4 1"

        self.wait_for_serial_output(wait_for_value=ERROR_STRIP_SEAL_TIMEOUT,
                                    error_condition=[ERROR_BAD_ARGS, "ERROR_OBJECT_NOT_READY"],
                                    test_step=True,
                                    wrapped_command=cmd)

        self.logging.info(TEST_COMPLETE + "SEALWAIT fluid does not reach seal position in 1ms")


    def test_sealwait_invalid_channels_parameters(self):
        self.logging.info(TEST_START + "SEALWAIT command responds with error if 'channels' value is invalid")

        self.setup_initial_fluid_position(initial_position_args=("15", "3"), cmd_str_with_args=FMOV_SPST_CMD_ARG)

        cmd = "INS SEALWAIT 16 3 1"  # First parameter is a 4 channel bitmap, so the highest value it can be is 1111 (15)

        self.wait_for_serial_output(wait_for_value="ERROR_NULL_PTR",
                                    error_condition=SEALWAIT_INDICATOR,
                                    test_step=True,
                                    wrapped_command=cmd)

        self.logging.info(TEST_COMPLETE + "SEALWAIT command responds with error if 'channels' value is invalid")

    def test_sealwait_invalid_target_parameters(self):
        self.logging.info(TEST_START + "SEALWAIT command responds with error if target position value is invalid")

        self.setup_initial_fluid_position(initial_position_args=("15", "0"), cmd_str_with_args=FMOV_SPST_CMD_ARG)

        cmd = "INS SEALWAIT 15 0 1"

        self.wait_for_serial_output(wait_for_value=ERROR_BAD_ARGS,
                                    error_condition=SEALWAIT_INDICATOR,
                                    wrapped_command=cmd,
                                    test_step=True)

        self.logging.info(TEST_COMPLETE + "SEALWAIT command responds with error if target position value is invalid")


    def test_sealwait_invalid_timeout_parameters(self):
        self.logging.info(TEST_START + "SEALWAIT command responds with error if timeout value is invalid")

        self.setup_initial_fluid_position(initial_position_args=("15", "3"), cmd_str_with_args=FMOV_SPST_CMD_ARG)

        cmd = "INS SEALWAIT 15 3 600001"

        self.wait_for_serial_output(wait_for_value=ERROR_BAD_ARGS,
                                    error_condition=SEALWAIT_INDICATOR,
                                    test_step=True,
                                    wrapped_command=cmd)

        self.logging.info(TEST_COMPLETE + "SEALWAIT command responds with error if timeout value is invalid")
