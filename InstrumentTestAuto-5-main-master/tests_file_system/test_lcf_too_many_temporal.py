from __future__ import absolute_import
from framework.test.base_constants import TEST_START, TEST_COMPLETE
from tests_file_system.base_test_lcf import BaseTestLcf


class TestLcfTooManyTemporal(BaseTestLcf):

    def test_lcf_too_many_temporal(self):
        title = "Confirm error too many temporal blocks in invalid LCF attempted to install"
        # Also checks lot file presence is correct.

        self.logging.info(TEST_START + title)

        # No specific callout in V5P2-TXT-1167 of which error the temporal correction issues should give,
        # but the errorname indicated invalid lotfile so should probably really be 106. We actually get 108 test
        # operation error, even on settings. Tracking this uncertainty under POCBUG-2224

        self.do_login_admin()
        self.install_load_and_check_invalid_lot_file(
            lot_file_no="0000001",
            lct_file="lcf_errors/lot_file_with_61_temporals.lct",
            error_code_settings=108,
            error_code_workflow=108,
            error_sub_code=2250,
            error_detail=(
                "ERROR: LF PARSING:: parsing halted at lot ID ASSAY_TEMP_CORRECTION "
                "(error: ERROR_LOTFILE_INVALID_TEMP_CORRECTION_TOO_MANY"),
        )

        self.logging.info(TEST_COMPLETE + title)
