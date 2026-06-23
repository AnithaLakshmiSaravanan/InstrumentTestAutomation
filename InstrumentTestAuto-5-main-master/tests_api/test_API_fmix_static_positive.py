from tests_api.base_API_fmix import BaseApiFmix, DEFAULT_TEST_TIMEOUT_SEC
from parameterized import parameterized

# Define positive tests for FMIX which use static parameters
STATIC_POSITIVE_TEST_PARAMS = [
    ("happy path valid fluid mix with optional frequency arg minimum value",
     "", ("3", "1", "0.1", "300", "1"), "NAME:XMSG_COMMAND_COMPLETE", 360),  # 6 minute timeout

    ("happy path valid fluid mix with optional frequency arg maximum value",
     "", ("3", "1", "1.0"), "NAME:XMSG_COMMAND_COMPLETE", DEFAULT_TEST_TIMEOUT_SEC),

    # cycles = 1 because not enough time for default (10)
    ("happy path valid fluid mix with optional timeout arg minimum value",
     "", ("3", "1", "1", "1", "1"), "NAME:XMSG_COMMAND_COMPLETE", DEFAULT_TEST_TIMEOUT_SEC),

    ("happy path valid fluid mix with optional timeout arg maximum value",
     "", ("3", "1", "1", "300"), "NAME:XMSG_COMMAND_COMPLETE", DEFAULT_TEST_TIMEOUT_SEC),

    ("happy path valid fluid mix with optional cycles arg minimum value",
     "", ("3", "1", "1", "10", "1"), "NAME:XMSG_COMMAND_COMPLETE", DEFAULT_TEST_TIMEOUT_SEC),

    ("happy path valid fluid mix with optional cycles arg maximum value",
     "", ("3", "1", "1", "300", "300"), "NAME:XMSG_COMMAND_COMPLETE", 360),  # 6 minute timeout

    ("happy path valid fluid mix with optional mixType arg value for open loop mixing",
     "", ("3", "1", "1", "200", "1", "0"), "NAME:XMSG_COMMAND_COMPLETE", DEFAULT_TEST_TIMEOUT_SEC),

    ("happy path valid fluid mix with optional mixType arg value for single point closed loop control",
     "", ("3", "1", "1", "200", "1", "1"), "NAME:XMSG_COMMAND_COMPLETE", DEFAULT_TEST_TIMEOUT_SEC),

    ("happy path valid fluid mix with optional mixType arg value for dual point closed loop control",
     "", ("3", "1", "1", "200", "1", "2"), "NAME:XMSG_COMMAND_COMPLETE", DEFAULT_TEST_TIMEOUT_SEC),

    ("happy path valid fluid mix with optional mixType arg value for hysteresis loop mixing",
     "", ("3", "1", "1", "200", "1", "3", "0.5", "0.1", "0", "1"), "NAME:XMSG_COMMAND_COMPLETE",
     DEFAULT_TEST_TIMEOUT_SEC),

    ("happy path valid fluid mix with optional mixDownStrokeProportion arg minimum value",
     "", ("3", "1", "1", "10", "1", "1", "0.1"), "NAME:XMSG_COMMAND_COMPLETE", DEFAULT_TEST_TIMEOUT_SEC),

    ("happy path valid fluid mix with optional mixDownStrokeProportion arg maximum value",
     "", ("3", "1", "1", "10", "1", "1", "1.0"), "NAME:XMSG_COMMAND_COMPLETE", DEFAULT_TEST_TIMEOUT_SEC),

    ("happy path valid fluid mix with optional openLoopCompensation arg minimum value",
     "", ("3", "1", "1", "200", "1", "1", "0.5", "0.1"), "NAME:XMSG_COMMAND_COMPLETE", DEFAULT_TEST_TIMEOUT_SEC),

    ("happy path valid fluid mix with optional openLoopCompensation arg maximum value",
     "", ("3", "1", "1", "200", "1", "1", "0.5", "1.0"), "NAME:XMSG_COMMAND_COMPLETE", DEFAULT_TEST_TIMEOUT_SEC),

    ("happy path valid fluid mix with optional dacOffest arg minimum value",
     "", ("3", "1", "1", "200", "1", "1", "0.5", "0.5", "0"), "NAME:XMSG_COMMAND_COMPLETE", DEFAULT_TEST_TIMEOUT_SEC),

    ("happy path valid fluid mix with optional dacOffest arg maximum value",
     "", ("3", "1", "1", "200", "1", "1", "0.5", "0.5", "4095"), "NAME:XMSG_COMMAND_COMPLETE",
     DEFAULT_TEST_TIMEOUT_SEC),

    ("happy path valid fluid mix with optional dacMagnitude arg minimum value",
     "", ("3", "1", "1", "200", "1", "1", "0.5", "0.5", "0", "1"), "NAME:XMSG_COMMAND_COMPLETE",
     DEFAULT_TEST_TIMEOUT_SEC),

    ("happy path valid fluid mix with optional dacMagnitude arg maximum value",
     "", ("3", "1", "1", "200", "1", "1", "0.5", "0.5", "0", "4095"), "NAME:XMSG_COMMAND_COMPLETE",
     DEFAULT_TEST_TIMEOUT_SEC)]


class TestFmixStaticPositive(BaseApiFmix):

    @parameterized.expand(STATIC_POSITIVE_TEST_PARAMS)
    def test_cmd_fmix(self, *args):
        self.check_cmd_fmix(*args)
