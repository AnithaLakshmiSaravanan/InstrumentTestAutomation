"""
Check we get an error trying to run an LCF with only 1 temporal correction block
"""
from __future__ import absolute_import
from framework.assay_general.base_test_general import BaseTestGeneral
from framework.config.ui_strings import UI_STRINGS
from framework.test.base_constants import TEST_START, TEST_COMPLETE


class TestTemporalErrorOnlyOne(BaseTestGeneral):

    def test_temporal_only_one(self):
        title = "Confirm error only single temporal correction block execution"

        self.logging.info(TEST_START + title)

        # Single temporal correction block found during processing, so gives 108

        self.do_login_admin()
        self.override_strip_barcode(1234567)
        log = self.execute_dry_lcf(
            error_condition="ERROR: ErrorCode=2421 (ERROR_TEMP_CORRECTION_INCOMPLETE_MATCH_BLOCKS)",
            lot_file="temporal/Temporal_Correction_One_Block.lct",
            scan_lot_file=True,
            sample_type="top",
            assay="generic2",
            log_in=False,
        )
        assert log is False, "Expected 2421 error"
        self.wait_for_serial_output(UI_STRINGS.ERROR_TEST_OPERATION_GUI, test_step=True)

        self.logging.info(TEST_COMPLETE + title)
