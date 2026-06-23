from tests_api.base_API_fmix import BaseApiFmix, DEFAULT_TEST_TIMEOUT_SEC
from parameterized import parameterized

# Define negative tests for FMIX
STATIC_NEGATIVE_TEST_PARAMS = [
    ("induce timeout by asking for 10 cycles in 1 second",
     "", ("3", "1", "1", "1", "10"), "ERROR_DXRUNNER_FMIX_TIMEOUT", DEFAULT_TEST_TIMEOUT_SEC),

    ("omit fluid mix precondition",
     "omit_precondition", ("3", "1"), "ERROR_FLUID_CHANNEL_INVALID_MOVE", DEFAULT_TEST_TIMEOUT_SEC),

    ("invalid channel mask with no channels specified",
     "", ("0", "1"), "ERROR_BAD_ARGS", DEFAULT_TEST_TIMEOUT_SEC),

    ("invalid mixLowerPosition above upper limit",
     "", ("3", "8"), "ERROR_FLUID_CHANNEL_INVALID_MOVE", DEFAULT_TEST_TIMEOUT_SEC),

    ("invalid frequency below lower limit",
     "", ("3", "1", "0"), "ERROR_BAD_ARGS", DEFAULT_TEST_TIMEOUT_SEC),

    ("invalid frequency above upper limit",
     "", ("3", "1", "1.1"), "ERROR_BAD_ARGS", DEFAULT_TEST_TIMEOUT_SEC),

    ("invalid timeout below lower limit",
     "", ("3", "1", "1", "0"), "ERROR_BAD_ARGS", DEFAULT_TEST_TIMEOUT_SEC),

    ("invalid timeout above upper limit",
     "", ("3", "1", "1", "301"), "ERROR_BAD_ARGS", DEFAULT_TEST_TIMEOUT_SEC),

    ("invalid cycles below lower limit",
     "", ("3", "1", "0.1", "10", "0"), "ERROR_BAD_ARGS", DEFAULT_TEST_TIMEOUT_SEC),

    ("invalid cycles above upper limit",
     "", ("3", "1", "1", "200", "301"), "ERROR_BAD_ARGS", DEFAULT_TEST_TIMEOUT_SEC),

    ("invalid mixType",
     "", ("3", "1", "1", "200", "1", "4"), "ERROR_BAD_ARGS", DEFAULT_TEST_TIMEOUT_SEC),

    ("invalid mixDownStrokeProportion above upper limit",
     "", ("3", "1", "1", "200", "1", "0", "1.1"), "ERROR_BAD_ARGS", DEFAULT_TEST_TIMEOUT_SEC),

    ("invalid openLoopCompensation above upper limit",
     "", ("3", "1", "1", "200", "1", "0", "0.5", "1.1"), "ERROR_BAD_ARGS", DEFAULT_TEST_TIMEOUT_SEC),

    ("invalid dacOffset above upper limit",
     "", ("3", "1", "1", "200", "1", "3", "0.5", "0.7", "4096"), "ERROR_BAD_ARGS", DEFAULT_TEST_TIMEOUT_SEC),

    ("invalid dacMagnitude above upper limit",
     "", ("3", "1", "1", "200", "1", "3", "0.5", "0.7", "777", "4096"), "ERROR_BAD_ARGS", DEFAULT_TEST_TIMEOUT_SEC)]


class TestFmixStaticNegative(BaseApiFmix):

    @parameterized.expand(STATIC_NEGATIVE_TEST_PARAMS)
    def test_cmd_fmix(self, *args):
        self.check_cmd_fmix(*args)
