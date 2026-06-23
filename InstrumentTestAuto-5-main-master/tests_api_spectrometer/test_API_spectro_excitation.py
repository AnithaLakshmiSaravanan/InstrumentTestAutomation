from __future__ import absolute_import
import re

from parameterized import parameterized

from framework.test.base_constants import ASSERTION_ERROR
from framework.test.test import BaseTestCase

EX_TIME_SCRIPT = """
SPH 1
SPM 50 0 {} 1 525 535
SPD
SPLED 0
"""

class TestApiSpectroExcitation(BaseTestCase):
    MODE_SCENARIOS = [
        # Excitation mode name, value
        ("None", 0),  # V5P2-SSYSVRF-15796
        ("Fixed", 1),  # V5P2-SSYSVRF-15798
        ("Concurrent", 2),  # V5P2-SSYSVRF-15802
        ("Permanent", 3)  # V5P2-SSYSVRF-15803
    ]

    @classmethod
    def setup_class(cls, **kwargs):
        super(TestApiSpectroExcitation, cls).setup_class()

        cls.disable_led_check()

    @parameterized.expand(MODE_SCENARIOS)
    def test_spectro_excitation_mode(self, mode_name, mode_value):
        self.log_start("Excitation mode {} {}".format(mode_value, mode_name))
        script = """
        SPH 1
        SPM 50 0 50000 {} 525 535
        SPD
        CPLD 06
        SPLED 0
        """.format(mode_value)

        EXCITATION_MODE_PATTERN = r"(?<=excitationMode=)(\d)"
        CPLD_REGISTER_PATTERN = r"(?<=CPLD READ REG:0x06 : Value:)(?P<register>\dx\d+)"

        output = str(self.execute_script_using_buff_upload(cmd_list=script.strip().split('\n')))
        mode_match = re.findall(EXCITATION_MODE_PATTERN, output)
        excitation_mode = int(mode_match[0])
        reg_match = re.findall(CPLD_REGISTER_PATTERN, output)

        register = int(reg_match[0], 16)

        assert excitation_mode == mode_value, "{}Excitation mode was {}, expected {}".format(ASSERTION_ERROR,
                                                                                             excitation_mode,
                                                                                             mode_value)
        assert register == mode_value, (
            "{}Excitation mode in CPLD register was {}, expected {}".format(ASSERTION_ERROR, register, mode_value))

        self.log_complete()

    TIME_SCENARIOS = [(0,),  # V5P2-SSYSVRF-15801
                      (100000,),
                      (50000,),  # V5P2-SSYSVRF-15800
                      (20000,)
                      ]

    @parameterized.expand(TIME_SCENARIOS)
    def test_spectro_excitation_time(self, expected_excitation_time):
        self.log_start("Excitation time {}".format(expected_excitation_time))
        script = EX_TIME_SCRIPT.format(expected_excitation_time)

        output = str(self.execute_script_using_buff_upload(cmd_list=script.strip().split('\n')))

        EXCITATION_TIME_PATTERN = r"(?<=excitationTimeUs=)(\d+)"
        time_match = re.findall(EXCITATION_TIME_PATTERN, output)
        excitation_time = int(time_match[0])
        assert excitation_time == expected_excitation_time, (
            "{}Excitation time was {}, expected {}".format(ASSERTION_ERROR, excitation_time,
                                                           expected_excitation_time))

        self.log_complete()

    def test_spectro_invalid_excitation_time(self):
        INVALID_EXCITATION_TIMES = [-1, 100001]
        for time in INVALID_EXCITATION_TIMES:
            self.log_start("Invalid excitation time, {}, responds bad args".format(time))
            script = EX_TIME_SCRIPT.format(time)

            output = str(self.execute_script_using_buff_upload(cmd_list=script.strip().split('\n')))

            assert "SPM, STATUS:ERROR_BAD_ARGS, PAYLOAD:{}}" in output, \
                ASSERTION_ERROR + "bad args error response not found in log"
            assert "ERROR: ScriptRunner Entered Error State, Code = 1001 : ERROR_BAD_ARGS" in output, \
                ASSERTION_ERROR + "script didn't enter error state due to bad args"

            self.log_complete()
