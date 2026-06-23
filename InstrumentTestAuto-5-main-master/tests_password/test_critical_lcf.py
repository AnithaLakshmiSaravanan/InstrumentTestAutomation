"""
Log in as test only user
Go to Settings & install LCF
Run test as critical access and check user recorded correctly
Log out
Log in as built in general user
Perform a Patient test with the LCF
"""
from __future__ import absolute_import
from framework.assay_general.TR_List import TestResultList
from framework.assay_general.constants import LOGIN_SCREEN, GENERAL_USER_PWD
from framework.config.ui_strings import UI_STRINGS
from framework.immuno.base_test_immuno import ERROR_IMMUNO_PROCESSING
from framework.password.base_test_password import BaseTestPassword

# Which lot file used here doesn't really matter as long as we get a result
LOT_FILE = "dry_lcfs/successive_loops_file1.lct"


class TestCriticalAccessLCF(BaseTestPassword):

    def load_lcf_via_settings(self, lot_file):
        """
        Load named LCF via setting menu
        @return:
        """
        assert self.overwrite_and_program_new_lot_file(
            lct_file_path=lot_file), 'Error programming new tag.'
        self.settings_install_lcf(do_login=False, user=UI_STRINGS.USER_CRITICAL_ACCESS)

    def get_user_from_tr(self):
        """ extract last result and return the user field
        """
        username = TestResultList().get_last_result().user_name
        self.logging.info("User from test record: {}".format(username))

        return username

    def test_critical_access_lcf_install(self):
        title = "Install an LCF as Critical Access user and run a test"
        self.logging.info("*** Test Start: {}".format(title))

        self.logging.info("Turn on critical access")
        self.toggle_critical_access()
        self.touch_ui_object(self.po.settings_po.home_button)
        self.touch_ui_object(self.po.home_screen.logout_button)
        self.wait_for_serial_output(LOGIN_SCREEN, test_step=True)

        self.logging.info("Login as critical access")
        assert self.do_login_critical_access(), "Expected critical access login to succeed"

        self.logging.info("Load LCF via settings menu")
        self.load_lcf_via_settings(LOT_FILE)

        self.logging.info("Run patient test as Critical Access")
        assert self.execute_dry_lcf(
            log_in=False,
            scan_lot_file=False,
            lot_file=LOT_FILE,
            error_condition=ERROR_IMMUNO_PROCESSING,
            assay="CRP",
            sample_type="PLASMA",
            script_timeout=150
        ), "Result not generated"

        self.logging.info("Check test record")
        assert self.get_user_from_tr() == UI_STRINGS.USER_CRITICAL_ACCESS, "Test record should record Critical Access user"

        self.logging.info("Switch to General User")
        self.touch_ui_object(self.po.home_screen.logout_button)
        self.wait_for_serial_output(LOGIN_SCREEN, test_step=True)
        self.do_login(GENERAL_USER_PWD)

        self.logging.info("Run patient test as General User, dont need to load LCF")
        assert self.execute_dry_lcf(
            log_in=False,
            scan_lot_file=False,
            lot_file=LOT_FILE,
            error_condition=ERROR_IMMUNO_PROCESSING,
            assay="CRP",
            sample_type="PLASMA",
            script_timeout=150
        ), "Result not generated"

        self.logging.info("Check test record")
        assert self.get_user_from_tr() == UI_STRINGS.GENERAL_USER_NAME, "Test record should record General user"

        self.logging.info("*** Test Completed: {}".format(title))
