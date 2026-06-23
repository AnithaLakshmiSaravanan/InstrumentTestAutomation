from __future__ import absolute_import
from framework.test.base_constants import TEST_START, TEST_COMPLETE
from tests_file_system.base_test_lcf import BaseTestLcf


class TestLcfBiasCheckFail(BaseTestLcf):

    def set_bad_bias(self):
        self.set_spectro_bias(0.91)

    def set_good_bias(self):
        self.set_spectro_bias(1.0)

    def test_bias_check_fail(self):
        title = "Confirm error 126-2237 when bias check fails in LCF attempted to install/load"
        # Also checks lot file presence is correct.

        self.logging.info(TEST_START + title)

        # First, set the bias to a known good value, so we can load the lot file without issue to check "load" behaviour
        self.set_good_bias()
        self.do_login_admin()

        # According to V5P2-TXT-1167, bias check in not in install checks for either workflow so we fall through to
        # strip checks (V5P2-TXT-400) and get error 126

        self.install_load_and_check_unusable_lot_file(
            lot_file_no="1234567",
            lct_file="lcf_errors/1234567_tight_bias.lct",
            error_code_settings=126,
            error_code_workflow=126,
            error_sub_code="ERROR_LOTFILE_OPTICAL_BIAS_LIMIT_CHECKS [2237]",
            error_detail="Test Type is not Supported - Optical bias failure",
            set_unusable_state=self.set_bad_bias,
        )

        self.logging.info(TEST_COMPLETE + title)
