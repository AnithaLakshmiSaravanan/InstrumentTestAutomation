from __future__ import absolute_import
from framework.data.spdg import SPDGData
from framework.immuno.immuno_constants import SPATIAL_SCAN, SPECTRO_WET_SCAN, QOS_OK_MESSAGE
from framework.test.base_constants import ASSERTION_ERROR
from framework.test.test import BaseTestCase

SCAN_SCRIPT = """
DISABLE_LED_CHECK
OCCONFIG 0 2000 3000
SSCPARAM 0 50 2000 27000 2 560 560
SSCPARAM 1 25 2000 27000 2 560 560
SSCPARAM 2 5 2000 27000 2 560 560
SPSC 0 1 50 3"""

class TestSpectroDataAfterNormalisation(BaseTestCase):
    def test_spectro_data_unchanged_after_qos(self):
        """ Converted from manual test V5P2-SSYSVRF-15823
            Verify the data in the spectrometer buffer (accessed by SPDG command) is unchanged after a normalisation
            operation is performed.  QOS performs a normalisation operation.
        """
        self.log_start("The normalisation operation shall not modify the spectrometer data in the measured data block.")

        spectra_per_position = 3
        # Run script to perform a scan and populate the buffer
        self.execute_script_using_buff_upload(SCAN_SCRIPT.strip().split('\n'))

        spdg = SPDGData(self)
        spdg.scan(data_type=SPATIAL_SCAN, scans_per_point=spectra_per_position, wet_dry=SPECTRO_WET_SCAN, channel=0)
        _, scan_data_before = spdg.csv(data_type=SPATIAL_SCAN, wet_dry=SPECTRO_WET_SCAN, channel=0)

        self.wait_for_serial_output(QOS_OK_MESSAGE, wrapped_command="INS QOS 0 0 560 560 1 0 0 0 1")

        spdg.scan(data_type=SPATIAL_SCAN, scans_per_point=spectra_per_position, wet_dry=SPECTRO_WET_SCAN, channel=0)
        _, scan_data_after = spdg.csv(data_type=SPATIAL_SCAN, wet_dry=SPECTRO_WET_SCAN, channel=0)

        assert scan_data_after == scan_data_before, (
                "{} Scan data differs after normalisation. Expected {} got {}".format(ASSERTION_ERROR,
                                                                                      scan_data_before,
                                                                                      scan_data_after))

        self.log_complete()
