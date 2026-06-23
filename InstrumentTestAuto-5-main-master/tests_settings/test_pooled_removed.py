from __future__ import absolute_import

from parameterized import parameterized

from framework.assay_general.base_test_general import BaseTestGeneral, MINIMAL_PAUSE
from framework.assay_general.constants import PATIENT_DETAIL_SCREEN, HOME_SCREEN_INDICATOR, SETTINGS_SCREEN, \
    TEST_MANAGEMENT_GUI, LOGIN_SCREEN
from framework.test.base_constants import TEST_STEP
from tests_file_system.operator import Operator

PARAMS = [("Standalone"),
          ("Connected")]

class TestPooledRemoved(BaseTestGeneral):

    def teardown(self):
        # Cancel from the test process screen and return Home.
        self.touch_ui_object(self.po.test_process.cancel_button_insert_strip)
        self.sleep(MINIMAL_PAUSE)
        try:
            self.touch_ui_object(self.po.test_process.cancel_test_progress_yes, wait_for=HOME_SCREEN_INDICATOR,
                                 test_step=True, timeout=15)
            self.touch_ui_object(self.po.home_screen.logout_button, wait_for=LOGIN_SCREEN, test_step=True)
        except AssertionError:
            self.logging.info("Teardown could not return to Login screen, performing full teardown")
            self.teardown_class()
            self.setup_class()

    def connected_preconditions(self):
        self.logging.info("*** PRE-CONDITION: add Connect settings so we see Connect version of Settings menu")
        self.settings_add_and_load([
            "Language 1",  # English
            "TestType 15 0 0",  # 15 is Pooled SARS-CoV-2 Ag.  0 sample types, sample type 0.
        ])
        self.logging.info("*** PRE-CONDITION: add Connect operator")
        operator = Operator(username="A", password="a")
        operator.add_to_instrument(self)
        self.wait_for_serial_output(LOGIN_SCREEN)

    def _check_no_pooled_button_on_home_screen(self):
        """
        The pooled patient detail entry screen shows the same console line as non-pooled patient detail entry, so we
        need to check the workflow up to 'insert strip' screen to confirm we've entered the Patient Test workflow, and
        so Pooled Test button was not on the Home Screen.
        If we select Next button after no patient details modal during Pooled workflow, we see the pooled patient detail
        entry list, NOT the Insert Strip screen.
        """
        self.touch_ui_object(self.po.home_screen.pooled_test_button, wait_for=PATIENT_DETAIL_SCREEN)
        self._leave_patient_details_form()
        try:
            self._confirm_patient_no_details(wait=True)  # waits for Insert Strip screen, throws exception if not found
        except AssertionError as ae:
            raise AssertionError("Pooled Test button was found on Home Screen") from ae

    @parameterized.expand(PARAMS)
    def test_pooled_removed(self, name):
        self.log_start(f"Test Pooled Tests have been removed - {name}")

        if name == "Standalone":
            tm_button = self.po.settings_po.test_management
            self.do_login_admin()
        else:  # Connected
            tm_button = self.po.settings_po.connect_test_management_admin
            self.connected_preconditions()
            self.do_connected_login(username="A", password="a")

        self.logging.info(f"{TEST_STEP} Check Pooled Test button is not on home screen initially")
        self._check_no_pooled_button_on_home_screen()
        # Return to home screen as check leaves us on Insert Strip screen if successful
        self._cancel_running_test(expected_state=HOME_SCREEN_INDICATOR)

        self.logging.info(f"{TEST_STEP} Navigate to where pooled test setting was and tap the toggle")
        self.touch_ui_object(self.po.home_screen.settings_button, wait_for=SETTINGS_SCREEN, test_step=True)
        self.touch_ui_object(tm_button, wait_for=TEST_MANAGEMENT_GUI, test_step=True)
        # We see test management log line again if pooled test toggle changes. Expect not to see this as toggle removed.
        toggle_log = self.touch_ui_object(self.po.settings_po.enable_pooled_test_button_tm,
                                          wait_for=TEST_MANAGEMENT_GUI,
                                          test_step=False)
        assert not toggle_log, "Pooled Test toggle was unexpectedly in Test Management menu"

        # Return to home screen
        self.touch_ui_object(self.po.settings_po.back_button, wait_for=SETTINGS_SCREEN, test_step=True)
        self.touch_ui_object(self.po.settings_po.home_button, wait_for=HOME_SCREEN_INDICATOR, test_step=True)

        self.logging.info(f"{TEST_STEP} Check Pooled Test button is not on home screen after toggle tapped")
        self._check_no_pooled_button_on_home_screen()

        self.log_complete()
