from __future__ import absolute_import
from framework.test.base_constants import TEST_START, TEST_COMPLETE
from tests_magnet.base_test_magnet import BaseTestMagnet


class TestMagentHomeResetToDefault(BaseTestMagnet):

    def test_magnet_home_reset_to_default(self):
        title = "Check magnet homes when resetting to default"
        self.logging.info(TEST_START + title)

        self.do_login_user()
        self._select_patient_test_from_home_screen()
        self.magnet_engage()
        # Reset to default happens after confirming patient details
        self._leave_patient_details_form()
        self._confirm_patient_no_details(wait=False)
        self.wait_for_serial_output("New position: MOVING_HOME", test_step=True)

        self.logging.info(TEST_COMPLETE + title)
