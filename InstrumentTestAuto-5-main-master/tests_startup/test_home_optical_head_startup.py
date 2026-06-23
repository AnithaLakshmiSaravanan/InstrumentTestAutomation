from __future__ import absolute_import
from framework.application.constants import ALL_ST_STARTUP_PASS
from framework.assay_general.constants import SPECTRO_MOTOR_COMMAND_COMPLETE
from framework.test.test import BaseTestCase
from framework.application.application import spectrometer_move_sph, spectrometer_head_move
from framework.immuno.immuno_constants import ERROR


class TestHomeOpticalHeadStartup(BaseTestCase):

    startup_log = None
    startup_log_lines = None
    HOME_POSITION = 0
    AWAY_POSITION = 1
    HOME_MESSAGE = "New position: HOME"
    AWAY_MESSAGE = "New position: AWAY"
    SELF_TEST_START_MESSAGE = "MEAS_STATE_STARTUP -> MEAS_STATE_SELF_TEST"
    SPECTRO_MIDDLE_POSITION = 2075

    @classmethod
    def setup_class(cls):
        cls.startup_log = super(TestHomeOpticalHeadStartup, cls).setup_class()

    @classmethod
    def teardown_class(cls):
        super(TestHomeOpticalHeadStartup, cls).teardown_class()

    def setup(self):
        pass  # The normal setup procedure will be run for every test

    def teardown(self):
        pass  # The normal teardown procedure will be run for every test

    def _get_log_line_number_of_message(self, log_lines, message):

        for index, string in enumerate(log_lines):
            if message in string:
                self.logging.debug('Found {} at {}'.format(message, index))
                return index

        return None

    def _verify_optical_head_home_before_st_start(self, log):
        startup_log_lines = log.replace('\r', '').split("\n")

        home_line_num = self._get_log_line_number_of_message(startup_log_lines, self.HOME_MESSAGE)
        st_start_line_num = self._get_log_line_number_of_message(startup_log_lines, self.SELF_TEST_START_MESSAGE)

        assert home_line_num < st_start_line_num, "*** Test step failed: Spectro head wasn't homed before self test start"

    def test_home_optical_head_startup(self):
        """
        Test to verify at startup the optical head is moved to home when instrument starts, before the self tests begin.
        """
        self.logging.info("*** TEST START: verify optical head is moved to the home position at startup")

        assert "Release-CI" in self.uut_meta['software_version'], \
            "*** ERROR: This test must run on Release CI as it uses start up self tests"

        sph_cmd = spectrometer_move_sph(self.AWAY_POSITION)
        sph_rsp = self.wait_for_serial_output(SPECTRO_MOTOR_COMMAND_COMPLETE, wrapped_command=sph_cmd, error_condition=ERROR)

        self.logging.info("SPH 1 output: {!s}".format(sph_rsp))

        assert self.AWAY_MESSAGE in sph_rsp, "*** Test step failed: Spectrometer head is not AWAY"

        power_on_output = self.restart_uut()
        self.logging.info("Power on output = {!s}".format(power_on_output))

        self._verify_optical_head_home_before_st_start(power_on_output)

        spt_cmd = spectrometer_head_move(self.SPECTRO_MIDDLE_POSITION)
        spt_rsp = self.wait_for_serial_output(SPECTRO_MOTOR_COMMAND_COMPLETE, wrapped_command=spt_cmd, error_condition=ERROR)
        self.logging.info("SPT output: {!s}".format(spt_rsp))

        power_on_output = self.restart_uut()
        self.logging.info("Power on output = {!s}".format(power_on_output))

        self._verify_optical_head_home_before_st_start(power_on_output)

        assert ALL_ST_STARTUP_PASS in power_on_output, "*** Test step failed: One or more self tests failed."

        self.logging.info("*** TEST END: verify optical head is moved to the home position at startup")
