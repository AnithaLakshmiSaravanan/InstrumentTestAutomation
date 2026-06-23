from __future__ import absolute_import
from framework.test.base_constants import TEST_START, TEST_COMPLETE
from tests_file_system.base_test_lcf import BaseTestLcf


class TestLcfThreshBlockClashStrict(BaseTestLcf):

    def test_lcf_thresh_block_clash_strict(self):
        title = "Confirm error 106 if threshold blocks clash in invalid LCF install (strict checking of error code versus reqs)"
        # Also checks lot file presence is correct.

        self.logging.info(TEST_START + title)

        # According to V5P2-TXT-1167, invalid lot files should have error 106 on both settings and test install
        # workflows. We actually get 109 on test workflow.

        # NB Typos in errors and filenames are as presented
        self.do_login_admin()
        self.install_load_and_check_invalid_lot_file(
            lot_file_no="5000569",
            lct_file="lcf_errors/CRP-5000569-DualQuantitativeBlocks-WithMachingResultIndex.lct",
            error_code_settings=106,
            error_code_workflow=106,
            error_sub_code=2217,
            error_detail="ERROR: LF PARSING:: Result 3 has multiple threhsolding type blocks",
        )

        self.logging.info(TEST_COMPLETE + title)
