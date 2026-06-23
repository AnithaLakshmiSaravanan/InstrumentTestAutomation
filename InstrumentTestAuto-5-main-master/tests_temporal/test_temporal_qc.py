from __future__ import absolute_import
import datetime
from datetime import datetime

from framework.assay_general.base_test_general import BaseTestGeneral
from framework.assay_general.constants import SCRIPT_RUNNER_ERROR
from framework.test.base_constants import TEST_START, TEST_COMPLETE, TEST_STEP


class TestTemporalQc(BaseTestGeneral):

    def teardown(self):
        # Restore real time
        self.set_instrument_time(datetime.now())

    def test_temporal_qc(self):
        title = "Temporal Correction on QC test"
        self.logging.info(TEST_START + title)

        self.overwrite_and_program_new_lot_file(lct_file_path="temporal/qc_check.lct")
        self.do_login_admin()
        self.settings_install_lcf(do_login=False)
        self.override_strip_barcode(2)

        self.logging.info(TEST_STEP + "Scheme 1 QC lot")
        self.set_instrument_time(datetime(2032, 1, 8))
        # Pre-curve result 203
        # Post-curve 406

        qc_lot = "1000-0000-0100-0042"
        self.execute_dry_lcf(
            error_condition=SCRIPT_RUNNER_ERROR,
            qc_lot_number=qc_lot,
            log_in=False,
            scan_lot_file=False,
        )
        result = self.get_results_from_last_tr()
        self.logging.info("Results are: {}".format(result))
        assert result[1] == "406.0", "Expected result 406.0"

        self.logging.info(TEST_STEP + "Scheme 2 QC lot")
        self.set_instrument_time(datetime(2032, 1, 9))
        # Pre-curve result 202
        # Post-curve 404
        # After multiplier 1.4, result 565.6

        qc_lot = "2039-0505-0500-0162"

        self.execute_dry_lcf(
            error_condition=SCRIPT_RUNNER_ERROR,
            qc_lot_number=qc_lot,
            log_in=False,
            scan_lot_file=False,
        )
        result = self.get_results_from_last_tr()
        self.logging.info("Results are: {}".format(result))
        assert result[1] == "565.6", "Expected result 565.6"

        self.logging.info(TEST_COMPLETE + title)
