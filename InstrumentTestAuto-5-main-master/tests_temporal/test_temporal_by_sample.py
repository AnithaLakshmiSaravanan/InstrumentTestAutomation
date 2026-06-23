"""
Check that TC varies by sample type correctly
Test we get adjusted correctly when there are > 2 blocks for one assay/sample/etc. combo
"""

from __future__ import absolute_import
import datetime
from datetime import datetime

from framework.assay_general.base_test_general import BaseTestGeneral
from framework.assay_general.constants import SCRIPT_RUNNER_ERROR
from framework.test.base_constants import TEST_START, TEST_COMPLETE

DATE_RESULTS_EXPECTED = {
    ("top", datetime(2032, 1, 10)): 101 * 2,
    ("top", datetime(2032, 1, 8)): 103 * 2,
    ("top", datetime(2032, 1, 6)): 106 * 2,
    ("top", datetime(2032, 1, 4)): 112 * 2,
    ("top", datetime(2032, 1, 2)): 124 * 2,
    ("bottom", datetime(2032, 1, 11)): 300 * 2,
    ("bottom", datetime(2032, 1, 10)): 301 * 2,
}


class TestTemporalSample(BaseTestGeneral):

    def teardown(self):
        # Restore real time
        self.set_instrument_time(datetime.now())

    def test_temporal_by_sample(self):
        title = "Temporal Correction vary by sample and multiple blocks"
        self.logging.info(TEST_START + title)

        # Lot file is valid from 2/1/2032 to 11/1/2032, we need to control the date exactly

        self.overwrite_and_program_new_lot_file(lct_file_path="temporal/many_blocks_2_sample_types.lct")
        self.do_login_admin()
        self.settings_install_lcf(do_login=False)

        for (sample, day), expected in DATE_RESULTS_EXPECTED.items():
            self.set_instrument_time(day)
            self.execute_dry_lcf(
                error_condition=SCRIPT_RUNNER_ERROR,
                sample_type=sample,
                assay="generic2",
                log_in=False,
                scan_lot_file=False,
            )
            result = self.get_results_from_last_tr()
            self.logging.info("Results are: {}".format(result))
            assert result[0] == str(float(expected)), (
                "Results not as expected for {} sample on {}. Got {} expected {}"
                .format(sample, day, result[0], expected))

        self.logging.info(TEST_COMPLETE + title)
