from __future__ import absolute_import
import re
from framework.application.application import show_spectrometer_register_dump
from framework.assay_general.base_test_general import BaseTestGeneral
from framework.immuno.base_test_immuno import ERROR_IMMUNO_PROCESSING

# Reusing upgrade LCF as it is "normal" and expected to pass
LCF_FILE = 'crp_binaries/CRP_1000243_dry_with_scan_file1.bin'


class TestLEDStatus(BaseTestGeneral):
    SPREG_OK = "RSP:{TYPE:SPREG, STATUS:OK_STATUS"
    EXCITATION_REGEXP = r"excitationControl\s+:\s*([0-9]+)"

    def teardown(self):
        """Turn off the LED at end"""
        self.set_excitation_enabled_disabled(0)

    def get_excitation(self):
        output = self.wait_for_serial_output(self.SPREG_OK,
                                             wrapped_command=show_spectrometer_register_dump(),
                                             test_step=True
                                             )
        match = re.search(self.EXCITATION_REGEXP, output)
        assert match, "Could not read excitation control value"
        return int(match.group(1))

    def wait_for_scan_and_get_excitation(self):
        DARK_MSG = "SPECTROMETER: DARK MEAS COMPLETE"
        self.wait_for_serial_output(DARK_MSG, timeout=150)
        self.sleep(1)
        return self.get_excitation()

    def test_led_status(self):
        """ Based on manual test V5P2-SSYSVRF-7489,  Release-CI build needed as CRP LCF has Bias Check block """
        self.log_start("Spectrometer LED is controlled correctly", "Release-CI")

        excitation = self.get_excitation()
        assert excitation == 0, "Expected LED to be off before test, got {}".format(excitation)

        verdict = self.execute_dry_lcf(
            error_condition=ERROR_IMMUNO_PROCESSING,
            lot_file=LCF_FILE,
            assay="CRP",
            sample_type="PLASMA",
            script_timeout=150,
            progress_check=self.wait_for_scan_and_get_excitation
        )
        assert verdict == 2, "Expect LED to be on during test processing, got {}".format(verdict)

        excitation = self.get_excitation()
        assert excitation == 0, "Expected LED to be off after test, got {}".format(excitation)

        self.disable_led_check()
        self.set_excitation_enabled_disabled(1)

        excitation = self.get_excitation()
        assert excitation == 3, "Expected LED to be on when forced on, got {}".format(excitation)

        self.set_excitation_enabled_disabled(0)

        excitation = self.get_excitation()
        assert excitation == 0, "Expected LED to be on when forced off, got {}".format(excitation)

        self.log_complete()
