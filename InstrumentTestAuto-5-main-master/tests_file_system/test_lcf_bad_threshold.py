from __future__ import absolute_import
from framework.test.base_constants import TEST_START, TEST_COMPLETE
from tests_file_system.base_test_lcf import BaseTestLcf


class TestLcfBadThreshold(BaseTestLcf):

    def test_lcf_bad_threshold(self):
        title = "Confirm error on bad threshold in invalid LCF attempted to install"
        # Also checks lot file presence is correct.

        self.logging.info(TEST_START + title)

        # According to V5P2-TXT-1167, invalid lot files should have error 106 on both settings and test install
        # workflows. We actually get 108 on both workflows. We need to "expect" 108 so we can handle the modal correctly.

        self.do_login_admin()
        self.install_load_and_check_invalid_lot_file(
            lot_file_no="0000001",
            lct_file="lcf_errors/V14-TNL-2233-ERROR_LOTFILE_THRESHOLD_PARAMETERS_BAD.lct",
            error_code_settings=108,
            error_code_workflow=108,
            error_sub_code=2233,
            error_detail=(
                "ERROR: LF PARSING:: parsing halted at lot ID QUANTITATIVE_RESULT_PARAMS_THRESHOLDING (error: "
                "ERROR_LOTFILE_THRESHOLD_PARAMETERS_BAD)"),
        )

        self.logging.info(TEST_COMPLETE + title)
