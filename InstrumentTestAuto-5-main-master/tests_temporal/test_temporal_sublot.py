from __future__ import absolute_import
import datetime
from datetime import datetime

from framework.assay_general.base_test_general import BaseTestGeneral
from framework.assay_general.constants import SCRIPT_RUNNER_ERROR
from framework.test.base_constants import TEST_START, TEST_COMPLETE


class TestTemporalSublot(BaseTestGeneral):

    def teardown(self):
        # Restore real time
        self.set_instrument_time(datetime.now())

    def test_temporal_sublot(self):
        title = "Temporal Correction with different sublot curves"
        self.logging.info(TEST_START + title)

        EXPECTED_RESULTS = {100001: "204.0",
                            300001: "102.0"}

        self.overwrite_and_program_new_lot_file(lct_file_path="temporal/sublot.lct")
        self.do_login_admin()
        self.settings_install_lcf(do_login=False)

        self.set_instrument_time(datetime(2032, 1, 9))

        for strip_no, expected in EXPECTED_RESULTS.items():
            self.override_strip_barcode(1000243, strip_no)
            self.execute_dry_lcf(
                error_condition=SCRIPT_RUNNER_ERROR,
                sample_type="top",
                assay="generic2",
                log_in=False,
                scan_lot_file=False,
            )
            result = self.get_results_from_last_tr()
            self.logging.info("Results are: {}".format(result))
            assert result[0] == expected, "Expected result for strip {} : {}".format(strip_no, expected)

        self.logging.info(TEST_COMPLETE + title)
