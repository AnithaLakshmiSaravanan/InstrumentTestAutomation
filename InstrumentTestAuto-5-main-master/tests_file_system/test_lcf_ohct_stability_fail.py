from __future__ import absolute_import
from framework.test.base_constants import TEST_START, TEST_COMPLETE, OK_STATUS
from tests_file_system.base_test_lcf import BaseTestLcf


class TestLcfStabilityCheckFail(BaseTestLcf):

    def setup(self):
        super(TestLcfStabilityCheckFail, self).setup()
        self.set_ohct_unstable()

    def teardown(self):
        self.set_ohct_stable()

    def set_ohct_unstable(self):
        return self.wait_for_serial_output(OK_STATUS, wrapped_command="DEV OHCT_STABILITY 0", test_step=True)

    def set_ohct_stable(self):
        return self.wait_for_serial_output(OK_STATUS, wrapped_command="DEV OHCT_STABILITY 1", test_step=True)

    def test_stability_check_fail(self):
        title = "Confirm error when OHCT stability check fails in LCF attempted to install/load"
        # Also checks lot file presence is correct.

        self.logging.info(TEST_START + title)

        # According to V5P2-TXT-1167, OHCT stability fail should have error 66 on test workflow and 65 on setting
        # workflow, and according to V5P2-TXT-400, error 66 on loading off SD card. We actually get 66 in all cases.
        # We need to "expect" 66 so we can handle the modal correctly.

        self.do_login_admin()
        self.set_ohct_stable()
        self.install_load_and_check_unusable_lot_file(
            lot_file_no="4000444",
            lct_file="lcf_errors/4000444_ohctblock.lct",
            error_code_settings=66,
            error_code_load=66,
            error_code_workflow=66,
            error_sub_code="ERROR: ERROR_LOTFILE_CAN_NOT_RUN_TEST_UNSTABLE_OHCT (2247)",
            error_detail="cannot be run - Unstable Instrument OHCT Subsystem",
            set_unusable_state=self.set_ohct_unstable
        )

        self.logging.info(TEST_COMPLETE + title)
