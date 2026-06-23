"""
* Testing SPT and SPH API commands to cover V5P2-SSYSREQ-19873 and V5P2-SSYSREQ-19872
  Replaces manual V5P2-SSYSVRF-9460 and V5P2-SSYSVRF-9459
* Extended to cover V5P2-SSYSVRF-9458, optics head is homed at start of tests
"""
from __future__ import absolute_import
from framework.test.nottest import nottest


from framework.application.application import spectrometer_head_move, spectrometer_move_sph
from framework.assay_general.base_test_general import BaseTestGeneral
from framework.assay_general.constants import HOME_SCREEN_INDICATOR, SETTINGS_SCREEN, TEST_MANAGEMENT_GUI
from framework.immuno.immuno_constants import XMSG_COMMAND_COMPLETE
from framework.test.base_constants import ASSERTION_ERROR, TEST_COMPLETE, TEST_START


SPECTRO_MOVING = "MOVING_{}"
SPECTRO_NEW_POSITION = "New position: "
REHOMING_MESSAGE = "LOG: New position: MOVING_HOME_AWAY by driving away for rehoming"
LOG_DEBUG = "====== GOT LOG ======\n{}\n====== END LOG ======"

class TestApiSpectroPos(BaseTestGeneral):
    """Test to move spectro head
    """
    startup_log = None

    @classmethod
    def setup_class(cls, nfc_tag='', nfc_fail_hard=False, assay='immuno'):
        cls.startup_log = super(TestApiSpectroPos, cls).setup_class()
        cls.log_start("Spectrometer positioning tests - setup_class", required_build_type="Release-CI")
        cls.startup_log = cls.startup_log.replace('\r', '').replace('\n', '')

    @nottest
    def _set_spectro_position_then_initiate_test(self, spectro_position, test_type):
        """
        Use the SPH command to set the spectrometer head HOME or AWAY, then initiate a test and return the serial log.
        @param spectro_position: str: Position to set the spectrometer to, "HOME" or "AWAY"
        @param test_type: str: Type of test to initiate, "QC" or "Patient"
        @return: str: serial log from starting the test
        """
        spectro_param = 1 if spectro_position == "AWAY" else 0
        cmd = spectrometer_move_sph(spectro_param)
        output = self.wait_for_serial_output(
            wait_for_value=XMSG_COMMAND_COMPLETE,
            timeout=10,
            test_step=True,
            wrapped_command=cmd
        )
        assert SPECTRO_NEW_POSITION + SPECTRO_MOVING.format(spectro_position) in str(output), (
             "{}Did not see MOVING_{} message in response to SPH".format(ASSERTION_ERROR, spectro_position))
        assert "LOG: New position: {}".format(spectro_position) in str(output), (
            "{}Did not see New position: {} message in response to SPH".format(ASSERTION_ERROR, spectro_position))

        if test_type.lower() == "qc":
            test_output = str(self._select_qc_test_from_home_screen())
        elif test_type.lower() == "patient":
            self._select_patient_test_from_home_screen()
            self.touch_ui_object(self.po.shared_objects.next_button)
            test_output = str(self._confirm_patient_no_details(wait=True))

        test_output += str(self.wait_for_serial_output("LOG: MEAS_STATE_TEST_PREPARE"))

        return test_output

    def test_home_and_away_called_on_startup(self):
        """
        check that the spectrometer is moved home and away during startup
        """

        self.logging.info('TEST START: {}'.format('Spectro moved to HOME and AWAY positions during startup'))
        assert SPECTRO_MOVING.format("HOME") in TestApiSpectroPos.startup_log, SPECTRO_MOVING.format("HOME") + ' not called during startup'
        assert SPECTRO_MOVING.format("AWAY") in TestApiSpectroPos.startup_log, SPECTRO_MOVING.format("AWAY") + ' not called during startup'
        self.logging.info('TEST END: {}'.format('Spectro moved to HOME and AWAY positions during startup'))

    def test_spectro_pos(self):
        """
        Testing spectrometer / optics head positioning when set via API command.
        Test optics head is homed before a test proceeds.
        """
        _test_purpose = "Check spectro positioning"
        self.logging.info(TEST_START + _test_purpose)
        # Type of test to initiate and spectrometer position
        SCENARIOS = [("Patient", "HOME"),
                     ("Patient", "AWAY"),
                     ("QC", "HOME"),
                     ("QC", "AWAY"),
                     ]

        self.do_login_admin()

        for test_type, spectrometer_position in SCENARIOS:
            spt_cmd = spectrometer_head_move(1975)  # Move optics head to the middle
            output = self.wait_for_serial_output(
                wait_for_value=XMSG_COMMAND_COMPLETE,
                timeout=10,
                test_step=True,
                wrapped_command=spt_cmd
            )
            assert "SOURCE:Spectro Motor" in output

            log = self._set_spectro_position_then_initiate_test(spectrometer_position, test_type)
            if spectrometer_position == "HOME":
                assert REHOMING_MESSAGE in log, (
                        "{}Re-homing message wasn't seen at start of {} test".format(ASSERTION_ERROR,
                                                                                     test_type) + LOG_DEBUG.format(log))
            assert SPECTRO_NEW_POSITION + SPECTRO_MOVING.format("HOME") in log, (
                    "{}Moving home message wasn't seen at start of {} test, {}".format(ASSERTION_ERROR,
                                                                                       test_type,
                                                                                       spectrometer_position) + LOG_DEBUG.format(log))
            assert "LOG: " + SPECTRO_NEW_POSITION + "HOME" in log, (
                    "{}Home position wasn't reached at start of {} test, {}".format(ASSERTION_ERROR,
                                                                                    test_type,
                                                                                    spectrometer_position) + LOG_DEBUG.format(log))
            self._cancel_running_test(HOME_SCREEN_INDICATOR)

        self.logging.info(TEST_COMPLETE + _test_purpose)
