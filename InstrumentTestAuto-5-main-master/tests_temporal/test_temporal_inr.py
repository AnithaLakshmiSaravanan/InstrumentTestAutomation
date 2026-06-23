from __future__ import absolute_import
from datetime import datetime

from framework.assay_general.constants import WHOLE_BLOOD_FILTER
from framework.inr.base_test_inr import BaseTestInr
from framework.inr.inr_constants import DIGIPOT_VALUES, LOWER_INR_TIMES
from framework.test.base_constants import TEST_START, TEST_COMPLETE, TEST_STEP


class TestTemporalInr(BaseTestInr):
    def teardown(self):
        # Restore real time
        self.set_instrument_time(datetime.now())

    def test_temporal_inr(self):
        title = "Check INR gets temporally corrected"

        self.logging.info(TEST_START + title)

        lot_file = "temporal/inr_with_tc.lct"
        assert self.overwrite_and_program_new_lot_file(lct_file_path=lot_file)

        self.set_instrument_time(datetime(2032, 1, 2))
        self.do_login_admin()

        self.logging.info(TEST_STEP + "Run INR patient test")
        self.inr_setup_no_patient(log_in=False,
                                  scan_lot_file=True)
        self.spike_found = False
        log = self.run_inr_sequence_with_ohct(
            DIGIPOT_VALUES,
            LOWER_INR_TIMES,
            WHOLE_BLOOD_FILTER
        )
        self.complete_to_end()

        self.logging.info(TEST_STEP + "Check result")
        # Result from cal curve is always 30.1
        # TC for day 9 is multiply by 2, add 9
        # Result should be 69.2
        # INR is result 2 found at index 2-1 = 1
        result = self.get_results_from_last_tr()
        self.logging.info("Results are: {}".format(result))
        assert result[1] == "69.2", "Expected INR result to be 69.2"

        self.logging.info(TEST_COMPLETE + title)
