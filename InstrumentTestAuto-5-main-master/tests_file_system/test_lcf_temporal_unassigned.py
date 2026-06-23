from __future__ import absolute_import
from framework.test.base_constants import TEST_START, TEST_COMPLETE
from tests_file_system.base_test_lcf import BaseTestLcf


class TestLcfTemporalUnassigned(BaseTestLcf):

    def test_lcf_temporal_unassigned(self):
        title = "Confirm error temporal blocks for unassigned assay in invalid LCF attempted to install"
        # Also checks lot file presence is correct.

        self.logging.info(TEST_START + title)

        # No specific callout in V5P2-TXT-1167 of which error the temporal correction issues should give,
        # but the errorname indicated invalid lotfile so should probably really be 106. We actually get 108 test
        # operation error, even on settings. Tracking this uncertainty under POCBUG-2224

        self.do_login_admin()
        self.install_load_and_check_invalid_lot_file(
            lot_file_no="0000001",
            lct_file="lcf_errors/temporal_correction_unassigned.lct",
            error_code_settings=108,
            error_code_workflow=108,
            error_sub_code=2249,
            error_detail=(
                "ERROR: LF PARSING:: parsing halted at lot ID ASSAY_TEMP_CORRECTION "
                "(error: ERROR_LOTFILE_INVALID_TEMP_CORRECTION_UNASSIGNED"),
        )

        self.logging.info(TEST_COMPLETE + title)
