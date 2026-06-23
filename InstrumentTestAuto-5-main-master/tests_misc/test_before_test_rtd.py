from __future__ import absolute_import
import re

from framework.test.nottest import nottest

from framework.assay_general.base_test_general import BaseTestGeneral
from framework.assay_general.constants import HOME_SCREEN_INDICATOR
from framework.test.base_constants import TEST_START, TEST_COMPLETE, OK_STATUS, TEST_STEP

OK_COMMAND_ACCEPTED = "OK_COMMAND_ACCEPTED"
SCAN_COUNT = 1700


class TestBeforeTestRtd(BaseTestGeneral):

    @nottest
    def prepare_patient_test(self):
        """
        Get ready to confirm patient test
        @return: None
        """
        self.do_login_user()
        self._select_patient_test_from_home_screen()
        self._leave_patient_details_form()

    def turn_on_heater(self):
        """
        Enable heater
        @return: None
        """
        self.wait_for_serial_output(OK_COMMAND_ACCEPTED, wrapped_command="INS HTR 1 40", test_step=True)

    def evict_piezos(self):
        """
        Make sure fluid controllers (i.e. piezos) are not at home
        @return:
        """
        self.wait_for_serial_output(OK_COMMAND_ACCEPTED, wrapped_command="INS PV 15 0", test_step=True)

    def start_clot_algorithm(self):
        """
        Initiate the RTINR engine so it can be stopped
        @return:
        """
        self.wait_for_serial_output(OK_STATUS,
                                    wrapped_command="INS SPTM {} 150 3 50 500 550 0 2000".format(SCAN_COUNT),
                                    test_step=True)
        self.sleep(2)
        self.wait_for_serial_output(OK_COMMAND_ACCEPTED, wrapped_command="INS RTINR 1", test_step=True)

    def check_heater_off(self):
        output = self.wait_for_serial_output(OK_STATUS, wrapped_command="INS HTR")
        assert "Heater On  : 0" in output, "Heater unexpectedly on"

    def check_LED_off(self):
        output = self._get_spectrometer_register_data()
        assert self.verify_spectro_led_is_off(output), "ERROR SPECTRO LED NOT OFF"

    def check_incomplete_inr_scans(self):
        """
        Check if the number of scans reached the amount requested
        @return: None
        """
        output = self.wait_for_serial_output(OK_STATUS, wrapped_command="INS GETINR")
        match = re.search(r'scanIndex\s+= (\d+)', output)
        assert int(match.group(1)) < SCAN_COUNT, "Expected early termination of RTINR"

    def test_before_test_reset_to_default(self):
        """
        Check for things getting reset to default
        Turn off clot algorithm
        Turn off excitation LED
        Disable heater
        Fluid controllers home
        Cover V5P2-SSYSREQ-15664, V5P2-SSYSREQ-15669, V5P2-SSYSREQ-15674, V5P2-SSYSREQ-15675
        """
        title = "Check things reset to default"
        self.logging.info(TEST_START + title)

        self.disable_led_check()

        for test_type in ("Patient", "QC"):
            self.logging.info(TEST_STEP + "Get ready to start {} test".format(test_type))

            if test_type == "Patient":
                self.prepare_patient_test()

            self.logging.info(TEST_STEP + "Put items in non-reset state")
            # Set up
            self.turn_on_heater()
            self.set_excitation_enabled_disabled(1)
            self.evict_piezos()
            self.start_clot_algorithm()

            # Reset to default happens after confirming patient details
            self.logging.info(TEST_STEP + "Confirm {} test".format(test_type))

            if test_type == "Patient":
                log = str(self._confirm_patient_no_details(wait=False))
            else:  # QC
                log = str(self._select_qc_test_from_home_screen())

            log += str(self.wait_for_serial_output("LOG: MEAS_STATE_TEST_PREPARE"))

            self.logging.info(TEST_STEP + "Check for actions")

            self.check_heater_off()
            self.check_LED_off()
            self.check_incomplete_inr_scans()
            # When no strip, piezos are set neutral rather than home.
            assert "LOG: Piezos sent to neutral" in log, "Piezos not set to neutral"
            assert "XMSG_REALTIME_INR_CLOT_RESULT, PAYLOAD:{nans}" in log, "Expected invalid clot time"

            self._cancel_running_test(HOME_SCREEN_INDICATOR)

        self.logging.info(TEST_COMPLETE + title)
