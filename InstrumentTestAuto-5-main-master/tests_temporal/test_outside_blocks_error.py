"""
With an LCF that has valid sets of TC, run on a date where one assay (but not the first) falls outside the TC blocks
and check we get an error
"""


from __future__ import absolute_import
import datetime
from datetime import datetime

from framework.assay_general.base_test_general import BaseTestGeneral
from framework.config.ui_strings import UI_STRINGS
from framework.test.base_constants import TEST_START, TEST_COMPLETE


class TestTemporalOutsideBlocks(BaseTestGeneral):

    def teardown(self):
        # Restore real time
        self.set_instrument_time(datetime.now())

    def test_temporal_date_outside_blocks(self):
        title = "Temporal Correction gives error when date is outside blocks for any assay with blocks"
        self.logging.info(TEST_START + title)

        # Lot file is valid from 2/1/2032 to 11/1/2032, we need to control the date exactly

        self.overwrite_and_program_new_lot_file(lct_file_path="temporal/many_blocks_2_sample_types.lct")
        self.do_login_admin()
        self.settings_install_lcf(do_login=False)

        self.set_instrument_time(datetime(2032, 1, 1))
        log = self.execute_dry_lcf(
            error_condition="ERROR: ErrorCode=2421 (ERROR_TEMP_CORRECTION_INCOMPLETE_MATCH_BLOCKS)",
            sample_type="top",
            assay="generic2",
            log_in=False,
            scan_lot_file=False,
        )
        assert log is False, "Expected error 2421 for temporal correction missing for Assay 2, 10 days from expiry"
        self.wait_for_serial_output(UI_STRINGS.ERROR_TEST_OPERATION_GUI, test_step=True)

        self.logging.info(TEST_COMPLETE + title)
