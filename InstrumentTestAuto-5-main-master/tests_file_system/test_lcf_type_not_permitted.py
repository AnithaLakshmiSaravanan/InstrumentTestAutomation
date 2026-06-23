from __future__ import absolute_import
from framework.test.base_constants import TEST_START, TEST_COMPLETE, REGION_UK, OK_STATUS, REGION_SPAIN
from tests_file_system.base_test_lcf import BaseTestLcf


class TestLcfTypeNotPermitted(BaseTestLcf):

    def set_type_permitted(self):
        self.set_instrument_region(REGION_SPAIN)
        self.wait_for_serial_output(OK_STATUS, wrapped_command="settings add TestType 3 1 1")
        self.wait_for_serial_output(OK_STATUS, wrapped_command="settings load")

    def set_type_not_permitted(self):
        self.wait_for_serial_output(OK_STATUS, wrapped_command="settings add Default")
        self.wait_for_serial_output(OK_STATUS, wrapped_command="settings load")
        self.set_instrument_region(REGION_UK)

    def test_lcf_type_not_permitted(self):
        title = "Confirm error if test type not permitted when LCF attempted to install/load"
        # Also checks lot file presence is correct.
        self.logging.info(TEST_START + title)

        # V5P2-TXT-1167 does not mention disallowed test type (although it has confusing comments about it for Region)
        # so falls through to strip checks V5P2-TXT-400 which has error 22, but actually settings gives error 108/23.
        # We need to "expect" 108/23 so we can handle the modal correctly.

        # Set the settings so that the type is permitted for initial install of lot file before testing load
        self.set_type_permitted()

        self.do_login_admin()

        # Sub-code 3515 error occurs on Load but not on settings. Related to POCBUG-2224? Setting relaxed option to
        # avoid this check
        self.install_load_and_check_unusable_lot_file(
            lot_file_no="6001092",
            lct_file="lcf_errors/6001092_nofranceregion.lct",
            error_code_settings=108,
            error_code_workflow=23,
            error_code_load=23,
            error_sub_code=3515,
            error_detail="Testtype[3] not supported",
            set_unusable_state=self.set_type_not_permitted,
            relaxed=True,
        )

        self.logging.info(TEST_COMPLETE + title)
