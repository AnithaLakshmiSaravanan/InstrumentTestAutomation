from tests_api.base_API_fmov import BaseFMOVApiCmd, DEFAULT_TEST_TIMEOUT_SEC
from parameterized import parameterized

################################
# Define negative tests for FMOV
################################
STATIC_NEGATIVE_PARAMETERS = [
    ("omit fluid move precondition",
     "omit_precondition", ("3", "1"), "FORWARD", "ERROR_FLUID_CHANNEL_INVALID_MOVE",
     DEFAULT_TEST_TIMEOUT_SEC),

    ("invalid channel mask outside range",
     ("15", "2"), ("16", "3"), "FORWARD", "ERROR_BAD_ARGS",
     DEFAULT_TEST_TIMEOUT_SEC),

    ("invalid fluid target position above supported position (check based on implementation up to position L)",
     ("15", "3"), ("15", "14"), "FORWARD", "ERROR_BAD_ARGS",
     DEFAULT_TEST_TIMEOUT_SEC),

    ("invalid optional rampSpeed arg above upper limit",
     ("15", "3"), ("15", "4", "61"), "FORWARD", "ERROR_FLUID_SPEED",
     DEFAULT_TEST_TIMEOUT_SEC),

    ("invalid optional timeout arg above upper limit",
     ("15", "3"), ("15", "4", "2.5", "601"), "FORWARD", "ERROR_BAD_ARGS",
     DEFAULT_TEST_TIMEOUT_SEC),

    ("invalid optional compensationMode arg",
     ("15", "3"), ("15", "4", "2.5", "65", "4"), "FORWARD", "ERROR_BAD_ARGS",
     DEFAULT_TEST_TIMEOUT_SEC),

    ("invalid optional overshoot compensation arg",
     ("15", "3"), ("15", "4", "2.5", "65", "1", "2"), "FORWARD", "ERROR_BAD_ARGS",
     DEFAULT_TEST_TIMEOUT_SEC),

    ("happy path valid forward fluid move with optional dryCheckEnabled arg enabled with pre-move",
     ("15", "1"), ("15", "2", "2.5", "65", "0", "0", "1"), "SIMULATE_PREMOVE",
     "ERROR_CODE:ERROR_FLUID_DRY_CHECK_FAILED",
     DEFAULT_TEST_TIMEOUT_SEC),

    ("invalid optional dryCheckEnabled arg",
     ("15", "3"), ("15", "4", "2.5", "65", "0", "0", "1000"), "FORWARD", "ERROR_BAD_ARGS",
     DEFAULT_TEST_TIMEOUT_SEC),

    ("invalid optional minimumTimeout arg exceeds timeout",
     ("15", "3"), ("15", "4", "2.5", "60", "0", "0", "0", "60001"), "FORWARD", "ERROR_BAD_ARGS",
     DEFAULT_TEST_TIMEOUT_SEC),

    ("valid minimumTimeout arg is greater than movement time",
     ("15", "2"), ("15", "3", "2.5", "60", "0", "0", "0", "59999"), "FORWARD", "XMSG_COMMAND_FAIL",
     DEFAULT_TEST_TIMEOUT_SEC),

    ("invalid optional minimumTimeout arg exceeds max as per V5P2-SSYSREQ-15239 : 600000ms (see POCBUG-1351)",
     ("15", "3"), ("15", "4", "2.5", "601", "0", "0", "0", "600001"), "FORWARD", "ERROR_BAD_ARGS",
     602),

]


class TestFmovStaticNegative(BaseFMOVApiCmd):

    @parameterized.expand(STATIC_NEGATIVE_PARAMETERS)
    def test_cmd_fmov(self, *args):
        self.check_cmd_fmov(*args)
