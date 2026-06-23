from __future__ import absolute_import

from parameterized import parameterized

from framework.immuno.base_test_immuno import BaseTestImmuno
from framework.immuno.immuno_constants import OCCONFIG_OK_MESSAGE, ERROR_BAD_ARGS

# Define positive tests which use static parameters
test_params = [
    # set channels
    ("V5P2-SSYSREQ-15380: happy path set channel 0", ("0", "3800", "3950"),  OCCONFIG_OK_MESSAGE),
    ("V5P2-SSYSREQ-15380: happy path set channel 1", ("1", "3800", "3950"),  OCCONFIG_OK_MESSAGE),
    ("V5P2-SSYSREQ-15380: happy path set channel 2", ("2", "3800", "3950"),  OCCONFIG_OK_MESSAGE),
    ("V5P2-SSYSREQ-15380: happy path set channel 2", ("3", "3800", "3950"),  OCCONFIG_OK_MESSAGE),
    # Below scenario fails due to POCBUG-1778, omit until bug is fixed.
    #("V5P2-SSYSREQ-15380: unhappy path set channel outside of range", ("4", "3800", "3950"),  ERROR_BAD_ARGS, 10),

    # set left edge past right edge
    ("V5P2-SSYSREQ-15383: error if left edge is beyond right", ("0", "3801", "3800"),  ERROR_BAD_ARGS),

    # left edge to min
    ("V5P2-SSYSREQ-15384: left edge is at minimum", ("0", "0", "3950"),  OCCONFIG_OK_MESSAGE),

    # right edge to max
    ("V5P2-SSYSREQ-15384: right edge is at maximum", ("0", "3800", "4400"),  OCCONFIG_OK_MESSAGE),
    ("V5P2-SSYSREQ-15384: right edge is beyond maximum", ("0", "3800", "4401"),  ERROR_BAD_ARGS)]

class TestApiOcconfig(BaseTestImmuno):
    """Test to verify API command OCCONFIG V5P2-SSYSVRF-15659
    """
    @classmethod
    def setup_class(cls, **kwargs):
        super(TestApiOcconfig, cls).setup_class(assay="crp")

    @parameterized.expand(test_params)
    def test_occonfig(self, _test_purpose, cmd_args, expected_string):
        self.log_start(_test_purpose)
        self.optical_channel_define(e_channel=cmd_args[0],
                                    left_edge=cmd_args[1],
                                    right_edge=cmd_args[2],
                                    wait_string=expected_string,
                                    timeout=3)
        self.log_complete()

