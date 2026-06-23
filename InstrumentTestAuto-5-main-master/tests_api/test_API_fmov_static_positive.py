from tests_api.base_API_fmov import BaseFMOVApiCmd, DEFAULT_TEST_TIMEOUT_SEC
from parameterized import parameterized

# Define positive tests which use static parameters for FMOV
STATIC_POSITIVE_PARAMETERS = [
    ("happy path valid forward fluid move with optional rampSpeed arg minimum value",
     ("15", "2"), ("15", "3", "0"), "FORWARD", "NAME:XMSG_COMMAND_COMPLETE",
     DEFAULT_TEST_TIMEOUT_SEC),

    ("happy path valid forward fluid move with optional rampSpeed arg maximum value",
     ("15", "2"), ("15", "3", "60"), "FORWARD", "NAME:XMSG_COMMAND_COMPLETE",
     DEFAULT_TEST_TIMEOUT_SEC),

    ("happy path valid forward fluid move with optional timeout arg minimum value",
     ("15", "2"), ("15", "3", "60", "1"), "FORWARD", "NAME:XMSG_COMMAND_COMPLETE",
     DEFAULT_TEST_TIMEOUT_SEC),

    ("happy path valid forward fluid move with optional timeout arg maximum value",
     ("15", "2"), ("15", "3", "60", "1000"), "FORWARD", "NAME:XMSG_COMMAND_COMPLETE",
     DEFAULT_TEST_TIMEOUT_SEC),

    ("happy path valid forward fluid move with optional compensationMode arg None",
     ("15", "2"), ("15", "3", "60", "65", "0"), "FORWARD", "NAME:XMSG_COMMAND_COMPLETE",
     DEFAULT_TEST_TIMEOUT_SEC),

    ("happy path valid forward fluid move with optional compensationMode arg ApplyPercentage",
     ("15", "2"), ("15", "3", "60", "65", "1"), "FORWARD", "NAME:XMSG_COMMAND_COMPLETE",
     DEFAULT_TEST_TIMEOUT_SEC),

    ("happy path valid forward fluid move with optional overshootCompensation arg minimum value",
     ("15", "2"), ("15", "3", "2.5", "65", "1", "0"), "FORWARD", "NAME:XMSG_COMMAND_COMPLETE",
     DEFAULT_TEST_TIMEOUT_SEC),

    ("happy path valid forward fluid move with optional overshootCompensation arg maximum value",
     ("15", "2"), ("15", "3", "2.5", "65", "1", "1"), "FORWARD", "NAME:XMSG_COMMAND_COMPLETE",
     DEFAULT_TEST_TIMEOUT_SEC),

    ("happy path valid forward fluid move with optional dryCheckEnabled arg disabled",
     ("15", "1"), ("15", "2", "2.5", "65", "0", "0", "0"), "FORWARD", "NAME:XMSG_COMMAND_COMPLETE",
     DEFAULT_TEST_TIMEOUT_SEC),

    ("happy path valid forward fluid move with optional dryCheckEnabled arg enabled",
     ("15", "1"), ("15", "2", "2.5", "65", "0", "0", "1"), "FORWARD", "NAME:XMSG_COMMAND_COMPLETE",
     DEFAULT_TEST_TIMEOUT_SEC),

    ("happy path valid forward fluid move with optional dryCheckEnabled arg disabled with pre-move",
     ("15", "1"), ("15", "2", "2.5", "65", "0", "0", "0"), "SIMULATE_PREMOVE", "NAME:XMSG_COMMAND_COMPLETE",
     DEFAULT_TEST_TIMEOUT_SEC),

    ("happy path valid forward fluid move with optional minimumTimeout arg minimum value",
     ("15", "2"), ("15", "3", "2.5", "65", "0", "0", "0", "0"), "FORWARD", "NAME:XMSG_COMMAND_COMPLETE",
     DEFAULT_TEST_TIMEOUT_SEC),

    # min needs to be < max
    ("happy path valid forward fluid move with optional minimumTimeout",
     ("15", "2"), ("15", "3", "2.5", "1000", "0", "0", "0", "100"), "FORWARD", "NAME:XMSG_COMMAND_COMPLETE",
     DEFAULT_TEST_TIMEOUT_SEC)
]


class TestFmovStaticPositive(BaseFMOVApiCmd):

    @parameterized.expand(STATIC_POSITIVE_PARAMETERS)
    def test_cmd_fmov(self, *args):
        self.check_cmd_fmov(*args)
