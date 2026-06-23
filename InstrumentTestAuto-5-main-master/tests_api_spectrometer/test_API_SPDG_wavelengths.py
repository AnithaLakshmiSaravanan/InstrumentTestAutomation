from __future__ import absolute_import
import datetime
import re

from framework.immuno.base_test_immuno import BaseTestImmuno, ERROR_IMMUNO_PROCESSING

#[2023-11-17T14:19:06.808]EVENT:{SOURCE:INS,ID:25,NAME:XMSG_SPECTRO_WAVELENGTHS_PRINT, PAYLOAD:{numberPixels=11, wavelengths: [540.4000, 542.3838, 544.3676, 546.3513, 548.3349, 550.3186, 552.3022, 554.2857, 556.2692, 558.2527, 560.2362], }}
#[2023-11-17T14:19:06.828]EVENT:{SOURCE:INS,ID:26,NAME:XMSG_SPECTRO_PRINT, PAYLOAD:{dataIndex=0, integrationTimeUs=50000.000000, delayTimeUs=2, excitationTimeUs=52, excitationMode=2, numberPixels=11, windowStartWavelength=540.400047 ,pixelData: [569.1334, 610.8698, 623.5172, 605.8109, 706.9901, 671.5774, 634.8999, 675.3716, 748.7266, 679.1658, 731.0202], averageCount=1, }}

SPECTRO_PRINT_RE = r'XMSG_SPECTRO_PRINT.*numberPixels=(?P<numberPixels>\d+).*pixelData:\s*\[(?P<pixelData>.*)\]'
SPECTRO_WAVES_RE = r'XMSG_SPECTRO_WAVELENGTHS_PRINT.*numberPixels=(?P<numberPixels>\d+).*wavelengths:\s*\[(?P<wavelengths>.*)\]'

class Test_SPDG_wavelengths(BaseTestImmuno):

    @classmethod
    def setup_class(cls):
        pass  # Performed as part of "test setup"


    @classmethod
    def teardown_class(cls, format_sd=True):
        pass  # Performed as part of "test teardown"


    def setup(self):
        '''Always run once per module at the start'''
        super(Test_SPDG_wavelengths, self).setup_class()
        return super(Test_SPDG_wavelengths, self).setup()

    def teardown(self):
        '''Always run at the end of each test'''
        super(Test_SPDG_wavelengths, self).teardown_class(format_sd=False)


    def test_spdg_wavelengths(self):
        """
            Check that SPDG is reporting wavelengths too and quantities match
        """
        self.logging.info('Test Start: SPDG Wavelengths')

        self.disable_led_check()

        # First in pattern is always 1 as we are not passing in arg, letting it default
        integration_pattern = [50, 20, 10]
        # Scan parameters for all scans
        current_channel = 1
        left_edge = 3800
        right_edge = 3890
        step_size = 10
        self.optical_channel_define(e_channel=current_channel, left_edge=left_edge, right_edge=right_edge)
        self.spectrometer_scan_measurement_parameters(index_number=0, int_time=integration_pattern[0], delay_time=2,
                                                      excitation_time=52, excitation_mode=2,
                                                      wavelength_min=540, wavelength_max=560,
                                                      )
        self.spectrometer_scan_measurement_parameters(index_number=1, int_time=integration_pattern[1], delay_time=2,
                                                      excitation_time=12, excitation_mode=2,
                                                      wavelength_min=540, wavelength_max=560,
                                                      )
        self.spectrometer_scan_measurement_parameters(index_number=2, int_time=integration_pattern[2], delay_time=2,
                                                      excitation_time=4, excitation_mode=2,
                                                      wavelength_min=540, wavelength_max=560,
                                                      )
        self.scan_spectrometer_channel(e_channel=current_channel, wet_scan=0, step_size=step_size,
                                       num_of_spectra_per_pos=3,
                                       )
        self.delay()
        self.scan_spectrometer_channel(e_channel=current_channel, wet_scan=1, step_size=step_size,
                                       num_of_spectra_per_pos=3,
                                       )

        output = self.get_spdg_raw_output(channel=current_channel, wet_or_dry=1)
        waves = re.findall(SPECTRO_WAVES_RE, output)
        pixels = re.findall(SPECTRO_PRINT_RE, output)
        floating_waves = [float(x) for x in waves[0][1].split(", ")]
        self.logging.info('Wavelengths reported as {!s}'.format(floating_waves))
        assert len(waves) == 1, "Expected exactly one XMSG_SPECTRO_WAVELENGTHS_PRINT"
        assert waves[0][0] == pixels[0][0], "Expected pixel count to match between first PIXELS and WAVELENGTH prints"
        assert waves[0][0] == pixels[-1][0], "Expected pixel count to match between last PIXELS and WAVELENGTH prints"
        assert int(waves[0][0]) == len(floating_waves), "Number of pixels doesnt match number of wavelengths printed"

        self.logging.info('Test End: SPDG Wavelengths')

