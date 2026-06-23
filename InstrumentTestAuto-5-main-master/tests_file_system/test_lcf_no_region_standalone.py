from __future__ import absolute_import
from framework.test.base_constants import TEST_START, TEST_COMPLETE
from tests_file_system.base_test_lcf import BaseTestLcf


class TestLcfNoRegionStandaloneFail(BaseTestLcf):

    def test_no_region_standalone_fail(self):
        title = "Confirm error when missing region in invalid LCF attempted to install (standalone)"
        # Also checks lot file presence is correct.

        self.logging.info(TEST_START + title)

        # Without settings, to test POCBUG-2215

        self.do_login_admin()
        self.install_load_and_check_invalid_lot_file(
            lot_file_no="5000255",
            lct_file="lcf_errors/5000255_NoRegionBlock.lct",
            error_code_settings=106,
            error_code_workflow=22,
            error_sub_code=None,
            error_detail="No region blocks provided in lotFile",
        )

        self.logging.info(TEST_COMPLETE + title)
