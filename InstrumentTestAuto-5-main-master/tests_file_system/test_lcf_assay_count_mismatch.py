from __future__ import absolute_import
from framework.test.base_constants import TEST_START, TEST_COMPLETE
from tests_file_system.base_test_lcf import BaseTestLcf


class TestLcfAssayCountMismatch(BaseTestLcf):

    def test_lcf_assay_count_mismatch(self):
        title = "Confirm error when mismatching assay counts in invalid LCF attempted to install"
        # Also checks lot file presence is correct.

        self.logging.info(TEST_START + title)

        self.do_login_admin()

        # According to V5P2-TXT-1167, invalid lot files should have error 106 on both settings and test install
        # workflows. We actually get 109 on test workflow. We need to "expect" 109 so we can handle the modal correctly.

        self.install_load_and_check_invalid_lot_file(
            lot_file_no="5000255",
            lct_file="lcf_errors/D-dimer_invalid_high_number_of_assays.lct",
            error_code_settings=106,
            error_code_workflow=109,
            error_sub_code=2217,
            error_detail="ERROR: LF PARSING:: pInfo->numberOfAssays = 5 :: pInfo->numberOfAssaysParsed = 3",
        )

        self.install_load_and_check_invalid_lot_file(
            lot_file_no="5000255",
            lct_file="lcf_errors/D-dimer_invalid_low_number_of_assays.lct",
            error_code_settings=106,
            error_code_workflow=109,
            error_sub_code=2217,
            error_detail="ERROR: LF PARSING:: pInfo->numberOfAssays = 1 :: pInfo->numberOfAssaysParsed = 3",
        )

        self.logging.info(TEST_COMPLETE + title)
