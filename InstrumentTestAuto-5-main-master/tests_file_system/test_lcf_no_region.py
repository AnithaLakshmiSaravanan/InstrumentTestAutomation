from __future__ import absolute_import
from framework.test.base_constants import TEST_START, TEST_COMPLETE, REGION_FRANCE
from tests_file_system.base_test_lcf import BaseTestLcf


class TestLcfNoRegionFail(BaseTestLcf):

    def test_no_region_fail(self):
        title = "Confirm error when missing region in invalid LCF attempted to install"
        # Also checks lot file presence is correct.

        self.logging.info(TEST_START + title)

        # According to V5P2-TXT-1167, lot files with missing regions should either be caught as invalid (106 for all
        # installs) or as bad region (55 for test workflow, 56 for settings). Its not clear which error should occur.
        # When connected, we get error 56 on setting install but test workflow falls through to the strip check 22.

        # This is actually an invalid lot file but since it doesn't get 106 or 109, instrument may not delete the lot
        # file after changes.

        self.set_instrument_region(REGION_FRANCE)

        self.do_login_admin()
        self.install_load_and_check_invalid_lot_file(
            lot_file_no="5000255",
            lct_file="lcf_errors/5000255_NoRegionBlock.lct",
            error_code_settings=56,
            error_code_workflow=22,
            error_sub_code=None,
            error_detail="No region blocks provided in lotFile",
        )

        self.logging.info(TEST_COMPLETE + title)
