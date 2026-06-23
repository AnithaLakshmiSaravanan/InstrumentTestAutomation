from __future__ import absolute_import
import re

from framework.application.application import spectro_scan_self_tst
from framework.application.constants import SPECTRO_ST_COMPLETED
from framework.immuno.immuno_constants import ERROR
from framework.test.base_constants import TEST_START, TEST_COMPLETE, ASSERTION_ERROR, TEST_STEP
from framework.test.test import BaseTestCase


class TestSpectroPlaquePosCalc(BaseTestCase):
    PLAQUE_POS_CALCD_REGEXP = r"SPECTRO_PLAQUE_POS_CALC: plaque calc start position: (?P<start>\d+), end position: (?P<end>\d+)"
    REUSED_PLAQUE_POSITIONS_REGEXP = r"SPECTRO_ST: plaque scan start position: (?P<start>\d+), end position: (?P<end>\d+)"
    PLAQUE_CALC_COMPLETE = "LOG: SpectroST: Result:"
    startup_log = ""

    @classmethod
    def setup_class(cls, **kwargs):
        cls.startup_log = super(TestSpectroPlaquePosCalc, cls).setup_class()
        assert "Release-CI" in cls.uut_meta['software_version'], \
            "This test must run on Release CI as it uses POST"

    def test_spectro_plaque_pos_calc(self):
        self.logging.info(TEST_START + "Spectrometer Plaque Calc")

        assert TestSpectroPlaquePosCalc.startup_log, ASSERTION_ERROR + "Didn't manage to get the startup log"
        SPECTRO_ST_TIMEOUT = 150

        match_startup = re.search(self.PLAQUE_POS_CALCD_REGEXP, TestSpectroPlaquePosCalc.startup_log)
        post_plaque_start = match_startup.group("start")
        post_plaque_end = match_startup.group("end")

        self.disable_led_check()

        self.logging.info(TEST_STEP +
                          "Check plaque positions used for self test run from API are same as were calculated during start up.")
        for iteration in [1, 2]:
            cmd = spectro_scan_self_tst()
            self_test_output = self.wait_for_serial_output(SPECTRO_ST_COMPLETED,
                                                           timeout=SPECTRO_ST_TIMEOUT,
                                                           wrapped_command=cmd,
                                                           error_condition=ERROR)
            self.logging.info("*** SPECTRO ST Output: {!s} *End output*".format(self_test_output))
            match_api = re.search(self.REUSED_PLAQUE_POSITIONS_REGEXP, self_test_output)
            api_st_start = match_api.group('start')
            api_st_end = match_api.group('end')

            assert api_st_start == post_plaque_start, \
                ASSERTION_ERROR + "Start position in ST {} does not match POST calc {}, iteration {}".format(
                    api_st_start, post_plaque_start, iteration)
            assert api_st_end == post_plaque_end, \
                ASSERTION_ERROR + "End position in ST {} does not match POST calc {}, iteration {}".format(
                    api_st_start, post_plaque_start, iteration)

        self.logging.info(TEST_STEP +
                          "Run the SPECTRO_PLAQUE_POS_CALC command & verify plaque start & end positions are output")
        plaque_calc_output = self.wait_for_serial_output(self.PLAQUE_CALC_COMPLETE,
                                                         timeout=SPECTRO_ST_TIMEOUT,
                                                         wrapped_command="INS SPECTRO_PLAQUE_POS_CALC",
                                                         error_condition=ERROR)

        self.logging.info("*** Plaque Calc Output: {!s} *End output*".format(plaque_calc_output))
        match = re.search(self.PLAQUE_POS_CALCD_REGEXP, plaque_calc_output)
        assert match, "Plaque calc did not display start & end positions: {}".format(self.PLAQUE_POS_CALCD_REGEXP)

        self.logging.info(TEST_COMPLETE + "Spectrometer Plaque Calc")
