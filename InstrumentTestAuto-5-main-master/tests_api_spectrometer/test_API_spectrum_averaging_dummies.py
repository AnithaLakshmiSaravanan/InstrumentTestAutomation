from __future__ import absolute_import
import re

from framework.immuno.base_test_immuno import BaseTestImmuno

AVERAGE_COUNT_REGEXP = r"averageCount=(?P<samples>\d+)"


class Test_Spectrum_Avg(BaseTestImmuno):
    def test_spectrum_avg_with_dummies(self):
        """
        Currently expected to fail because of POCBUG-1989
        """
        self.logging.info('Test Start: !!! Expected to fail - POCBUG-1989 !!! Spectrum Averaging with dummy scans')

        self.disable_led_check()

        dummy_scan_pattern = [1,2,3]
        sample_pattern_pattern = [[1,2,3], [1,4,5], [1,29,30]]
        current_channel = 1
        for sample_pattern in sample_pattern_pattern:

            self.logging.info('Run pattern {!s}'.format(sample_pattern))
            for dummy_scans in dummy_scan_pattern:
                self.logging.debug("Performing scan on channel: {!s} with {!s} dummy scan".format(current_channel, dummy_scans))
                self.optical_channel_define(e_channel=current_channel, left_edge=3800, right_edge=3890)
                self.spectrometer_scan_measurement_parameters(index_number=0, int_time=50, delay_time=2,
                                                              excitation_time=52, excitation_mode=2,
                                                              wavelength_min=540, wavelength_max=560,
                                                              )
                self.spectrometer_scan_measurement_parameters(index_number=1, int_time=20, delay_time=2,
                                                              excitation_time=12, excitation_mode=2,
                                                              wavelength_min=540, wavelength_max=560,
                                                              sample_count=sample_pattern[1])
                self.spectrometer_scan_measurement_parameters(index_number=2, int_time=10, delay_time=2,
                                                              excitation_time=4, excitation_mode=2,
                                                              wavelength_min=540, wavelength_max=560,
                                                              sample_count=sample_pattern[2])
                self.scan_spectrometer_channel(e_channel=current_channel, wet_scan=0, step_size=10,
                                               num_of_spectra_per_pos=3,
                                               number_of_dummy_scans=dummy_scans)
                self.delay()
                self.scan_spectrometer_channel(e_channel=current_channel, wet_scan=1, step_size=10,
                                               num_of_spectra_per_pos=3,
                                               number_of_dummy_scans=dummy_scans,
                                               )

                output = self.get_spdg_raw_output(channel=current_channel, wet_or_dry=1)

                samples = [int(x) for x in re.findall(AVERAGE_COUNT_REGEXP, output)]
                expected_samples = sample_pattern * ((3950 - 3800) / 10)

                self.logging.info('SPDG output of averaging samples used: {!s}'.format(samples))

                assert samples == expected_samples, "Did not get expected pattern of averaging"
        self.logging.info('Test End: Spectrum Averaging with dummy scans')
