from __future__ import absolute_import
import datetime
from datetime import datetime

from framework.assay_general.base_test_general import BaseTestGeneral
from framework.assay_general.constants import SCRIPT_RUNNER_ERROR
from framework.test.base_constants import TEST_START, TEST_COMPLETE

DATE_RESULTS_EXPECTED = {
    datetime(2032, 1, 1): ['8024.0', '4440.0'],
    datetime(2032, 1, 2): ['8007.8', '5277.6'],
    datetime(2032, 1, 10): ['6436.6', '11373.6'],
    datetime(2032, 1, 11): ['6060.0', '12060.0'],
}


class TestTemporalCalc(BaseTestGeneral):

    def teardown(self):
        # Restore real time
        self.set_instrument_time(datetime.now())

    def test_temporal_calc(self):
        title = "Temporal Correction calculations"
        self.logging.info(TEST_START + title)

        # Lot file is valid from 1/1/2032 to 11/1/2032, we need to control the date exactly

        self.overwrite_and_program_new_lot_file(lct_file_path="temporal/interpolation_100243.lct")
        self.do_login_admin()
        self.settings_install_lcf(do_login=False)

        for day, expected in DATE_RESULTS_EXPECTED.items():
            self.set_instrument_time(day)
            self.execute_dry_lcf(
                error_condition=SCRIPT_RUNNER_ERROR,
                sample_type="top",
                assay="generic2",
                log_in=False,
                scan_lot_file=False,
            )
            result = self.get_results_from_last_tr()
            self.logging.info("Results are: {}".format(result))
            assert result == expected, "Results not as expected for {}".format(day)

        self.logging.info(TEST_COMPLETE + title)
