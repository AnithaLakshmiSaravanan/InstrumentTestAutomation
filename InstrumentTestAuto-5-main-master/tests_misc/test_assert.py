from __future__ import absolute_import
from framework.assay_general.base_test_general import BaseTestGeneral
from framework.test.base_constants import OK_STATUS


class TestAssert(BaseTestGeneral):

    def test_assert(self):
        self.log_start("Check that Instrument ASSERT is detected")

        # We don't want the ASSERT to fail just because it asserts,
        # as we are trying to confirm that campaign runner detects the
        # assert message in the log and otherwise the test will be recorded as a pass
        self.wait_for_serial_output(OK_STATUS,
                                    wrapped_command="ASSERT",
                                    test_step=False)

        self.log_complete()
