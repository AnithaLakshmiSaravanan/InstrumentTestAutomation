from __future__ import absolute_import
import datetime

from framework.test.base_constants import TEST_START, TEST_COMPLETE
from tests_file_system.base_test_lcf import BaseTestLcf


class TestLcfExpiry(BaseTestLcf):

    def setup(self):
        super(TestLcfExpiry, self).setup()
        self.orig_time = self.get_instrument_time()

    def teardown(self):
        self.restore_time()

    def restore_time(self):
        self.logging.info("Back to the future")
        self.set_instrument_time(datetime.datetime.now())
        restored_time = self.get_instrument_time()
        self.logging.info("Original time {}".format(self.orig_time))
        self.logging.info("Time now {}".format(restored_time))

    def set_date_past_expiry(self):
        self.set_instrument_time(datetime.datetime(year=2031, month=1, day=1))
        self.wake_screen()

    def test_lcf_expiry(self):
        title = "Confirm error when expired LCF attempted to install/load"
        # Also checks lot file presence is correct.

        self.logging.info(TEST_START + title)

        # According to V5P2-TXT-1167, expired lot files should have error 53 on test workflow, 64 on settings, and
        # according to V5P2-TXT-400 error 26 on loading.

        self.do_login_admin()

        self.install_load_and_check_unusable_lot_file(
            lot_file_no="5000305",
            lct_file="lcf_errors/5000305_expires_01JAN2030.lct",
            error_code_settings=54,
            error_code_workflow=53,
            error_code_load=26,
            error_sub_code=2201,
            error_sub_code_workflow=2244,
            error_detail="ERROR: LF PARSING:: parsing halted at lot ID LOT_IDENTIFICATION_PARAMS "
                         "(error: ERROR_LOTFILE_EXPIRED",
            set_unusable_state=self.set_date_past_expiry,
        )

        self.logging.info(TEST_COMPLETE + title)
