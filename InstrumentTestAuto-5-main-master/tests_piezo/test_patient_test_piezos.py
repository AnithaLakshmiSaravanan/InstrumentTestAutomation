from __future__ import absolute_import
from framework.assay_general.base_test_general import BaseTestGeneral


class TestPatientTestPiezos(BaseTestGeneral):
    """ Check the piezos are not moved during patient start as per POCBUG-2130
    the door already open when we confirm patient details
    """
    SPECTRO_ST_START_WAVELENGTH = 525
    SPECTRO_ST_END_WAVELENGTH = 545
    st_log = ""

    def setup(self):
        pass  # The normal setup procedure will be run for every test

    def teardown(self):
        self.disable_piezo_logging()

    def begin_patient_workflow(self):
        self.do_login_user()
        self._select_patient_test_from_home_screen()

    def test_patient_test_still_piezos(self):
        """
        Check the fix for POCBUG-2130
        """
        purpose = "Patient Test start should not move the piezos"
        self.logging.info("*** Test Start: {}".format(purpose))

        self.begin_patient_workflow()
        self.sleep(2)
        self._open_the_door(wait_for_a_response=False)
        self.sleep(2)
        self._leave_patient_details_form()

        self.logging.info("About to start patient test setup")

        self.enable_piezo_logging()

        self._confirm_patient_no_details(wait=False)
        patient_test_startup = self.wait_for_serial_output(
            "LOG: MEAS_STATE_TEST_PREPARE",
            test_step=True,
            error_condition="LOG: Piezos sent to neutral"
        )
        assert patient_test_startup, "Piezos were moved after door open"

        self.disable_piezo_logging()
        self.check_piezos_stay_still(patient_test_startup)

        self.logging.info("*** Test Completed: {}".format(purpose))
