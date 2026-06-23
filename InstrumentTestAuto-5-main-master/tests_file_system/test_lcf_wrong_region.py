from __future__ import absolute_import
from framework.test.base_constants import TEST_START, TEST_COMPLETE, REGION_FRANCE, REGION_UK, OK_STATUS
from tests_file_system.base_test_lcf import BaseTestLcf


class TestLcfWrongRegion(BaseTestLcf):

    def set_region_bad(self):
        self.set_instrument_region(REGION_FRANCE)

    def set_region_good(self):
        self.set_instrument_region(REGION_UK)
        # ALso need to enable the test type we are using for this region
        self.wait_for_serial_output(OK_STATUS, wrapped_command="settings add TestType 3 1 1 1 1 1 1")
        self.wait_for_serial_output(OK_STATUS, wrapped_command="settings load")

    def test_lcf_wrong_region(self):
        title = "Confirm error when current region not supported in LCF attempted to install/load"
        # Also checks lot file presence is correct.

        self.logging.info(TEST_START + title)

        # According to V5P2-TXT-1167, wrong region lot files should have error 55 on test workflow, 56 on settings, and
        # according to V5P2-TXT-400 error 22 on loading.

        self.set_region_good()

        self.do_login_admin()
        self.install_load_and_check_unusable_lot_file(
            lot_file_no="6001092",
            lct_file="lcf_errors/6001092_nofranceregion.lct",
            error_code_settings=56,
            settings_error_check={
                "name": "Test strip lot not permitted",
                "payload": "Test strip lot is not permitted in this region.",
            },
            error_code_workflow=55,
            workflow_error_check={
                "name": "Test strip lot not permitted",
                "payload": (
                    "This test strip lot is not permitted in this region. "
                    "To continue, insert a valid test strip or cancel test."
                ),
            },
            error_code_load=22,
            load_error_check={
                "name": "Test strip lot not permitted",
                "payload": (
                    "This test strip lot is not permitted in this region. "
                    "To continue, insert a valid test strip or cancel test."
                ),
            },
            error_sub_code=None,
            error_detail="Region[{}] France not supported".format(REGION_FRANCE),
            set_unusable_state=self.set_region_bad,
        )

        self.logging.info(TEST_COMPLETE + title)
