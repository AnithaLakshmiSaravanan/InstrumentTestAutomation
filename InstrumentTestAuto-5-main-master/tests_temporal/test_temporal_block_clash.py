from __future__ import absolute_import
from datetime import datetime

from framework.assay_general.base_test_general import BaseTestGeneral
from framework.config.ui_strings import UI_STRINGS
from framework.test.base_constants import TEST_START, TEST_COMPLETE


class TestTemporalBlockClash(BaseTestGeneral):
    def teardown(self):
        # Restore real time
        self.set_instrument_time(datetime.now())

    def test_temporal_block_clash(self):
        title = "Error on execution when two temporal blocks clash"

        self.logging.info(TEST_START + title)

        # There's a double block for 4 days to expiry so 3 to 7 days to expiry should all give error
        self.set_instrument_time(datetime(2032, 1, 8))
        self.do_login_admin()
        log = self.execute_dry_lcf(
            error_condition="ERROR: ErrorCode=2422 (ERROR_TEMP_CORRECTION_SAME_DATE_FOUND)",
            lot_file="temporal/block_clash.lct",
            scan_lot_file=True,
            sample_type="top",
            assay="generic2",
            log_in=False,
        )
        assert log is False, "Expected block clash error 2422"
        self.wait_for_serial_output(UI_STRINGS.ERROR_TEST_OPERATION_GUI, test_step=True)

        self.logging.info(TEST_COMPLETE + title)
