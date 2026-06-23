from __future__ import absolute_import
import datetime
import re

from framework.immuno.base_test_immuno import BaseTestImmuno, ERROR_IMMUNO_PROCESSING
from framework.test.base_constants import ISO_DATE_FORMAT
from framework.util.datacheck import in_tolerance


AVERAGE_COUNT_REGEXP = r"averageCount=(?P<samples>\d+)"
SPECTRO_LOG_REGEXP = re.compile(
    r"\[(?P<time>[0-9:.\-T]+)\]LOG: (?P<log>New position:.*|SPECTROMETER: .* MEAS COMPLETE)", flags=re.MULTILINE)


class Test_Spectrum_Avg(BaseTestImmuno):
    @classmethod
    def setup_class(cls):
        pass  # Performed as part of "test setup"

    @classmethod
    def teardown_class(cls, format_sd=True):
        pass  # Performed as part of "test teardown"

    def setup(self):
        '''Always run once per module at the start'''
        super(Test_Spectrum_Avg, self).setup_class()
        return super(Test_Spectrum_Avg, self).setup()

    def teardown(self):
        '''Always run at the end of each test'''
        super(Test_Spectrum_Avg, self).teardown_class(format_sd=False)

    @staticmethod
    # This is a shortcut median, not generic enough for use elsewhere
    def median(data):
        data.sort()
        mid = len(data) // 2
        return data[mid]

    def get_scan_times(self, timelog):
        """
            Calculate from a timestamped log the gap between illuminated scans and the previous log message.
            Use this to calculate time it took to do scans so we can check it scales with averaging.
            Take the median across all the scans for a given integration period to eliminate outliers
        """
        entries = SPECTRO_LOG_REGEXP.findall(timelog)
        last_time = None
        index = 0
        values = [[], [], []]
        self.logging.info("Entries: {!s}".format(entries))
        for timestamp, log in entries:
            time = datetime.datetime.strptime(str(timestamp), ISO_DATE_FORMAT)
            if last_time:
                # Calculate time since last log message in milliseconds
                diff_time = int((time - last_time).total_seconds() * 1000)
                if log == "SPECTROMETER: ILLUMINATED MEAS COMPLETE":
                    values[index].append(diff_time)
                    # Keep track of which integration period:
                    index = (index + 1) % 3
            last_time = time
        return [self.median(x) for x in values]

    def test_spectrum_avg(self):
        """
            Check that spectrum averaging is self-reporting correctly, by checking the SPDG logging of sample counts
            Check also that the time taken scales with number of samples requested
        """
        self.logging.info('Test Start: Spectrum Averaging')

        self.disable_led_check()

        # First in pattern is always 1 as we are not passing in arg, letting it default
        sample_pattern_pattern = [[1, 2, 3], [1, 4, 5], [1, 29, 30]]
        integration_pattern = [50, 20, 10]
        # Times are rounded to spectrometer ticks
        rounded_integration = [80, 40, 40]
        # Scan parameters for all scans
        current_channel = 1
        left_edge = 3800
        right_edge = 3890
        step_size = 10
        for sample_pattern in sample_pattern_pattern:
            self.logging.info('Run pattern {!s}'.format(sample_pattern))
            self.optical_channel_define(e_channel=current_channel, left_edge=left_edge, right_edge=right_edge)
            self.spectrometer_scan_measurement_parameters(index_number=0, int_time=integration_pattern[0], delay_time=2,
                                                          excitation_time=52, excitation_mode=2,
                                                          wavelength_min=540, wavelength_max=560,
                                                          )
            self.spectrometer_scan_measurement_parameters(index_number=1, int_time=integration_pattern[1], delay_time=2,
                                                          excitation_time=12, excitation_mode=2,
                                                          wavelength_min=540, wavelength_max=560,
                                                          sample_count=sample_pattern[1])
            self.spectrometer_scan_measurement_parameters(index_number=2, int_time=integration_pattern[2], delay_time=2,
                                                          excitation_time=4, excitation_mode=2,
                                                          wavelength_min=540, wavelength_max=560,
                                                          sample_count=sample_pattern[2])
            self.scan_spectrometer_channel(e_channel=current_channel, wet_scan=0, step_size=step_size,
                                           num_of_spectra_per_pos=3,
                                           )
            self.delay()
            timelog = self.scan_spectrometer_channel(e_channel=current_channel, wet_scan=1, step_size=step_size,
                                                     num_of_spectra_per_pos=3,
                                                     clear_timestamps=False)
            times = self.get_scan_times(timelog)
            # Calculated times are rounded integration multiplied by number of samples to average
            expected_times = [a * b for a, b in zip(rounded_integration, sample_pattern)]
            self.logging.info(
                'Scan times for pattern {!s} are {!s}, expected {!s}'.format(sample_pattern, times, expected_times))
            # Check that all scan times are in tolerance
            assert all([in_tolerance(a, b, 20) for a, b in zip(times, expected_times)]), "Scan times do not match"

            output = self.get_spdg_raw_output(channel=current_channel, wet_or_dry=1)

            samples = [int(x) for x in re.findall(AVERAGE_COUNT_REGEXP, output)]
            # sample pattern should be repeated for the number of steps needed to cover channel
            expected_samples = sample_pattern * ((right_edge - left_edge) // step_size)

            self.logging.info('SPDG output of averaging samples used: {!s}'.format(samples))

            # Number of samples used logged should match exactly
            assert samples == expected_samples, "Did not get expected pattern of averaging"

        self.logging.info('Test End: Spectrum Averaging')

    def test_temporal_unaveraged(self):
        """
            Confirm that temporal scan is not impacted by SSCPARAM setting averaging on
        """
        self.logging.info("TEST START: Temporal unaveraged")

        LOT_FILE = "molecular/inr_temporal_unaveraged.bin"
        output = self.execute_dry_lcf(error_condition=ERROR_IMMUNO_PROCESSING,
                                      lot_file=LOT_FILE,
                                      assay="INR",
                                      sample_type="capillary",
                                      test_processing_log=True,
                                      script_timeout=150)
        samples = [int(x) for x in re.findall(AVERAGE_COUNT_REGEXP, output)]
        self.logging.info('SPDG output of averaging samples used: {!s}'.format(samples))
        # Check that all scans log their sample count as 1
        assert all([x == 1 for x in samples]), "Averaging found during temporal scan unexpectedly"
        self.logging.info("TEST END: Temporal unaveraged")
