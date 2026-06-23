from __future__ import absolute_import
import re

from framework.assay_general.base_test_general import BaseTestGeneral
from framework.immuno.immuno_constants import SPSC_DARK_MES_COMPLETE, SPSC_COMMAND_COMPLETE
from framework.test.base_constants import ASSERTION_ERROR, TEST_COMPLETE, TEST_START, TEST_STEP

SETUP_SCRIPT = """
OCCONFIG 0 2200 2400
SSCPARAM 0 1 2000 50000 2 500 515 1
SSCPARAM 0 50 2000 50000 2 525 535 1
SSCPARAM 0 200 2000 50000 2 645 650 1
"""

class TestAPIDarkMeasurement(BaseTestGeneral):
    """Test dark measurements take place when expected by spectrometer scan commands.
       Covers manual tests V5P2-SSYSVRF-15807 and V5P2-SSYSVRF-15842
    """
    def test_spsc_dark_measurement(self):
        self.log_start("V5P2-SSYSVRF-15842 Dark measurement done for every spectrum per position")

        self.logging.info(TEST_STEP + "Set up for spectro commands")
        self.disable_led_check()
        self._open_the_door()
        self._insert_a_strip("XMSG_STRIP_DETECTED")
        self._close_the_door()
        self.execute_script_using_buff_upload(SETUP_SCRIPT.strip().splitlines())
        self.logging.info(TEST_STEP + "Set up complete")

        SCENARIOS = [
            ("SPSC Default # spectra per position", "INS SPSC 0 1", 3),
            ("SPSC 1 spectrum per position", "INS SPSC 0 1 10 1", 1),
            ("SPSC 2 spectra per position", "INS SPSC 0 1 10 2", 2),
            ("SPSC 3 spectra per position", "INS SPSC 0 1 10 3", 3),
            ("SSC 1 spectrum per position", "INS SSC 0 10 100 1", 1),
            ("SPM 1 spectrum per position", "INS SPM 10 1000 20000 2 500 515 1", 1),
            ("SPTM", "INS SPTM 100 100 1 50 500 515 0 50 50 1", 1),
        ]

        for name, command, spectra_per_position in SCENARIOS:
            self.last_serial_data = None
            self.logging.info(TEST_STEP + "Test the command {}".format(name))
            output = str(self.wait_for_serial_output(SPSC_COMMAND_COMPLETE, wrapped_command=command, timeout=120))

            if "SPTM" not in command:  # SPTM does all scans at same position, don't check spectra per position
                spectro_results = self.extract_spectro_values_from_log(output)
                assert spectro_results['numberOfSpectraPerPosition'] == spectra_per_position, \
                    ASSERTION_ERROR + "Expected {} spectra, got {}".format(spectra_per_position,
                                                                           spectro_results['numberOfSpectraPerPosition'])

            assert output.count(SPSC_DARK_MES_COMPLETE) == spectra_per_position, \
                ASSERTION_ERROR + "Expected {} dark measurements, got {}".format(spectra_per_position,
                                                                                 output.count(SPSC_DARK_MES_COMPLETE))

        self.log_complete()
