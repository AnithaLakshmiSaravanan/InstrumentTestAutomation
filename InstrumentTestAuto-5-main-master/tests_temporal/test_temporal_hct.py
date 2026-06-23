from __future__ import absolute_import
from datetime import datetime

from framework.assay_general.base_test_general import BaseTestGeneral
from framework.test.base_constants import TEST_START, TEST_COMPLETE


class TestTemporalHct(BaseTestGeneral):
    def teardown(self):
        # Restore real time
        self.set_instrument_time(datetime.now())

    def test_temporal_hct(self):
        title = "Check Hct gets temporally corrected"

        self.logging.info(TEST_START + title)

        self.set_instrument_time(datetime(2032, 1, 11))
        self.do_login_admin()
        log = self.execute_dry_lcf(
            error_condition="ERROR: ErrorCode",
            lot_file="temporal/temporal_on_hct.lct",
            scan_lot_file=True,
            sample_type="plasma",
            assay="ntprobnp",
            log_in=False,
        )
        result = self.get_results_from_last_tr()
        self.logging.info("Results are: {}".format(result))
        assert result[0] == "1.1", "Expected Hct to be 1.1"

        self.logging.info(TEST_COMPLETE + title)
