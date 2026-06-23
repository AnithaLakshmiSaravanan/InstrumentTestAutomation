from tests_api.base_API_fmov import BaseFMOVApiCmd, DEFAULT_TEST_TIMEOUT_SEC
from parameterized import parameterized

################################
# Define negative tests for FMOV
################################
STATIC_NEGATIVE_PARAMETERS = [
    ("invalid fluid target position above supported position as per V5P2-SSYSREQ-15225 (POCBUG-2409)",
     ("15", "3"), ("15", "12"), "FORWARD", "ERROR_BAD_ARGS",
     DEFAULT_TEST_TIMEOUT_SEC),

]


class TestFmovStaticNegativeBugs(BaseFMOVApiCmd):

    @parameterized.expand(STATIC_NEGATIVE_PARAMETERS)
    def test_cmd_fmov(self, *args):
        self.check_cmd_fmov(*args)
