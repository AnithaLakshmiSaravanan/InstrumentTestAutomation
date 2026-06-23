import numpy

from framework.immuno.base_test_immuno import BaseTestImmuno
from framework.immuno.immuno_constants import TEMPORAL_SCAN


class TestSptmDefault(BaseTestImmuno):

    def test_sptm_default(self):
        self.log_start("SPTM with default parameters")

        self.disable_led_check()
        sptm_log = self.wait_for_serial_output("XMSG_SPECTRO_SCAN_DATA_COMPLETED",
                                    wrapped_command="INS SPTM",
                                    test_step=True,
                                    timeout=220)

        # This confirms that we get results from channel 0
        spdg_log = self.get_spdg_raw_output(0, 0, TEMPORAL_SCAN)
        assert 'integrationTimeUs=50000.000000' in spdg_log, "Expected 50ms integration period"
        assert 'excitationMode=3' in spdg_log, "Expected excitation mode 3"
        assert 'delayTimeUs=20' in spdg_log, "Expected 20us delay"
        assert 'excitationTimeUs=100' in spdg_log, "Expected 100us excitation time"
        assert 'LOG: SPECTROMETER: DARK MEAS COMPLETE' in sptm_log, "Expected dark measurement"
        assert "numberOfSpectraAcquired       =  1800" in sptm_log, "Did not acquire expected 1800 spectra"
        wavelengths = self.get_spdg_wavelengths(spdg_log)
        assert numpy.isclose(wavelengths[-1], 530.0, atol=2), "End wavelength not close to 530"
        # This last check will fail until POCBUG-2319 is fixed
        assert numpy.isclose(wavelengths[0], 530.0, atol=2), "Start wavelength not close to 530"

        self.log_complete()
