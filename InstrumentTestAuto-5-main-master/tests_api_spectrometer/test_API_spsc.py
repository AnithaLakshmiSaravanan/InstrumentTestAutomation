from __future__ import absolute_import
import numpy as np

from framework.application.application import get_scan_data
from tests_api_spectrometer.base_test_spectrometer import BaseTestSpectrometer, DEFAULT_STEP_SIZE, DEFAULT_SPECTRA_PER_POSITION, \
    DEFAULT_DUMMY_SCANS, DEFAULT_INTEGRATION_TIMES, DEFAULT_PRE_EXCITATION, DEFAULT_EXCITATION, DEFAULT_EXCITATION_MODE, \
    DEFAULT_MIN_WAVELENGTH, DEFAULT_MAX_WAVELENGTH
from framework.immuno.immuno_constants import SPATIAL_SCAN, SPECTRO_DRY_SCAN, \
    SPECTRO_WET_SCAN, ERROR_NO_SPDG_DATA, SSCPARAM_OK_MESSAGE, \
    ERROR_BAD_ARGS, SPSC_COMMAND_ACCEPTED
from framework.test.base_constants import ASSERTION_ERROR, XMSG_COMMAND_COMPLETE, TEST_STEP




class TestApiSPSC(BaseTestSpectrometer):
    """
    Tests to verify API command SPSC.  See S-RD-DOUT-00224 Instrument Embedded Application APIs for details.
    """
    @classmethod
    def setup_class(cls, **kwargs):
        super(TestApiSPSC, cls).setup_class()
        cls.disable_led_check()

    def teardown(self):
        self.move_spectrometer_head()

    def test_1_spsc_scan_buffer(self):  # Test must run before other tests populate the buffers
        """
        The command to perform a series of spatial fluorophore optical sensor scans for a given channel shall assign the
        data to the specified channel's wet/dry results buffer. Notes: This is assigned through a parameter.
        Converted from manual test V5P2-SSYSVRF-15829
        """
        channel_min = 1000
        channel_max = 2000
        spectra_per_position = 1
        step_size = 100
        num_positions = (channel_max - channel_min) / step_size

        self.log_start("Spectro measurements assigned to provided channel's wet/dry results buffer")

        self.logging.info(TEST_STEP + "Check no measurements in channel 0 & 1 wet & dry buffers before scan performed")
        for scan_type in [SPECTRO_DRY_SCAN, SPECTRO_WET_SCAN]:
            for channel in range(0, 2):
                self.wait_for_serial_output(ERROR_NO_SPDG_DATA, test_step=True,
                                            error_condition=XMSG_COMMAND_COMPLETE,
                                            wrapped_command=get_scan_data(SPATIAL_SCAN, channel, scan_type))

        for channel in range(0, 2):
            self.logging.info(TEST_STEP + "Perform a dry scan in channel {}".format(channel))
            self.optical_channel_define(channel, channel_min, channel_max)
            self.spsc_scan_and_store_data(channel, SPECTRO_DRY_SCAN, step_size, spectra_per_position)

            self.logging.info(TEST_STEP + "Verify scan data is in the buffer for dry scan, channel {}".format(channel))
            assert len(self.scans[0].get_measurements_by_position()) == num_positions, \
                "{}didn't see data for every scan position, expected {} got {}".format(
                    ASSERTION_ERROR, num_positions, len(self.scans[0].get_measurements_by_position()))

            self.logging.info(TEST_STEP + "Verify scan data is NOT in the buffer for channel {} wet".format(channel))
            self.wait_for_serial_output(ERROR_NO_SPDG_DATA, test_step=True, error_condition=XMSG_COMMAND_COMPLETE,
                                        wrapped_command=get_scan_data(SPATIAL_SCAN, channel, SPECTRO_WET_SCAN))

        self.logging.info(TEST_STEP + "Verify scan data is NOT in the buffer for dry scan, channels 2 & 3")
        for channel in range(2, 4):
            self.wait_for_serial_output(ERROR_NO_SPDG_DATA, test_step=True, error_condition=XMSG_COMMAND_COMPLETE,
                                        wrapped_command=get_scan_data(SPATIAL_SCAN, channel, SPECTRO_DRY_SCAN))

        self.log_complete()


    def test_spsc_valid_args(self):
        scenarios = [
            # V5P2-SSYSVRF-15812
            ("Wet scan valid spectra per position (3)", None, None, SPECTRO_WET_SCAN, 10, 3),
            ("Wet scan valid spectra per position (2)", None, None, SPECTRO_WET_SCAN, 10, 2),
            # V5P2-SSYSVRF-15826
            ("Max number of measurements (300)", 0, 3000, SPECTRO_WET_SCAN, 10, 1),
            ("Valid number of measurements (120)", 0, 3000, SPECTRO_WET_SCAN, 50, 2),
        ]
        self.restart_uut()  # setup to reset channel config
        self.disable_led_check()

        for scenario in scenarios:
            name, channel_min, channel_max, scan_type, step_size, spectra_per_position = scenario
            self.log_start("SPSC valid args test: {}".format(name))

            if channel_min is not None:
                self.optical_channel_define(0, channel_min, channel_max)
            else:  # If channel start and end parameters aren't provided, expect default values for them
                channel_min = 920
                channel_max = 1700

            expected_spectra_acquired = ((channel_max - channel_min) / step_size) * spectra_per_position

            self.spsc_scan_and_store_data(0, scan_type, step_size, spectra_per_position)

            assert self.scans[-1].begin_position == channel_min, \
                ASSERTION_ERROR + "Begin position is {}, expected {}".format(self.scans[-1].begin_position, channel_min)

            assert self.scans[-1].step_size == step_size, \
                ASSERTION_ERROR + "Step size is {}, expected {}".format(self.scans[-1].step_size, step_size)

            assert self.scans[-1].spectra_per_position == spectra_per_position, \
                "{}Spectra per position is {}, expected {}".format(ASSERTION_ERROR, self.scans[-1].spectra_per_position,
                                                                   spectra_per_position)

            assert self.scans[-1].num_spectra_acquired == expected_spectra_acquired, \
                ASSERTION_ERROR + "Total spectra is {}, expected {}".format(self.scans[-1].num_spectra_acquired,
                                                                            expected_spectra_acquired)
            self.log_complete()

    def test_spsc_start_position(self):
        """
        Scan a wide area (0 - 4000) then a narrower area (1000-3000).  The data in the narrower area will be similar to
        the data at the same locations in the first scan if the correct start position was used by the second scan.
        Converted from manual test V5P2-SSYSVRF-15824
        """
        STEP_SIZE = 50
        SPECTRA_PER_POS = 1
        spectro_scans = [
            {  # Scan wide channel to gather data for comparison
                'channel': 0,
                'channel_min': 0,
                'channel_max': 4000,
                'scan_data': []
            },
            {  # Scan narrower channel
                'channel': 1,
                'channel_min': 1000,
                'channel_max': 3000,
                'scan_data': []
            }
        ]

        self.log_start("SPSC uses provided start position and scans defined channel")

        for scan in spectro_scans:
            num_positions = (scan['channel_max'] - scan['channel_min']) / STEP_SIZE

            self.logging.info(TEST_STEP + "Define the channel, scan it and verify the scan parameters were as expected")
            self.optical_channel_define(scan['channel'], scan['channel_min'], scan['channel_max'])
            self.spsc_scan_and_store_data(scan['channel'], SPECTRO_DRY_SCAN, STEP_SIZE, SPECTRA_PER_POS)

            assert self.scans[-1].begin_position == scan['channel_min'], (
                ASSERTION_ERROR + "Begin position is {}, expected {}".format(self.scans[-1].begin_position,
                                                                             scan['channel_min']))
            assert self.scans[-1].number_steps == num_positions, (
                ASSERTION_ERROR + "Number of Steps are {}, expected {}".format(self.scans[-1].number_steps, num_positions))

            assert self.scans[-1].step_size == STEP_SIZE, (
                    ASSERTION_ERROR + "Step size is {}, expected {}".format(self.scans[-1].step_size, STEP_SIZE))

            assert self.scans[-1].spectra_per_position == SPECTRA_PER_POS, \
                ASSERTION_ERROR + "{} spectra per position, expected {}".format(self.scans[-1].spectra_per_position,
                                                                                SPECTRA_PER_POS)

            self.logging.info(TEST_STEP + "Get scanned data for wavelength and positions of interest")
            wavelength = 525
            start_position = spectro_scans[1]['channel_min'] + STEP_SIZE  # Skip first measurement as it's an outlier
            end_position = spectro_scans[1]['channel_max'] - STEP_SIZE  # Channel end position is not scanned
            scan['scan_data'] = self.scans[-1].get_measurement_subset(wavelength, start_position, end_position)

        self.logging.info(TEST_STEP + "Calculate the difference between the two channels' data points at the same "
                                      "positions, values should be similar if the correct region was scanned")

        scaling = max(spectro_scans[0]['scan_data'])  # Get the largest scan value to scale the differences
        channel_data_diffs = [abs(x - y) for x, y in zip(spectro_scans[1]['scan_data'], spectro_scans[0]['scan_data'])]
        max_diff = max(channel_data_diffs)
        median_diff = np.median(channel_data_diffs)

        self.logging.info("All diffs: {}\nScaling: {}\nMax diff: {}\nMedian diff: {}".format(
            channel_data_diffs, scaling, max_diff, median_diff))

        assert max_diff / scaling < 0.1, ASSERTION_ERROR + "Biggest diff is >= 10%, {}".format(max_diff / scaling)
        assert median_diff / scaling < 0.02, ASSERTION_ERROR + "Median diff is >= 2%, {}".format(median_diff / scaling)

        self.log_complete()

    def test_spsc_defaults(self):
        self.log_start("SPSC default values are used when parameters are not provided")
        channel = 0
        channel_min = 1000
        channel_max = 2000
        # 2nm wavelength tolerance specified in V5P2-OPTICALREQ-19
        wavelength_tolerance = 2.0

        self.logging.info(TEST_STEP + "Scan a channel without providing optional parameters")
        self.optical_channel_define(channel, channel_min, channel_max)
        self.spsc_scan_and_store_data(channel, SPECTRO_DRY_SCAN)
        scan = self.scans[0]

        self.logging.info(TEST_STEP + "Verify expected default values were used")
        assert scan.dark_measurements > 0, ASSERTION_ERROR + "Dark measurement wasn't performed"
        assert scan.step_size == DEFAULT_STEP_SIZE, ASSERTION_ERROR + "Step size mismatch: {}".format(scan.step_size)

        assert scan.spectra_per_position == DEFAULT_SPECTRA_PER_POSITION, \
            ASSERTION_ERROR + "Spectra mismatch: {}".format(scan.spectra_per_position)
        assert scan.dummy_scans == DEFAULT_DUMMY_SCANS, \
            ASSERTION_ERROR + "Dummy scans mismatch: {}".format(scan.dummy_scans)
        assert tuple(scan.integration_times) == DEFAULT_INTEGRATION_TIMES, \
            ASSERTION_ERROR + "Integration times mismatch: {}".format(scan.integration_times)


        assert scan.delay_times[0] == DEFAULT_PRE_EXCITATION, \
            "{}Pre-excitation got {} expected{}".format(ASSERTION_ERROR, scan.delay_times[0], DEFAULT_PRE_EXCITATION)
        assert scan.excitation_times[0] == DEFAULT_EXCITATION, \
            "{}Excitation time got {} expected {}".format(ASSERTION_ERROR, scan.excitation_times[0], DEFAULT_EXCITATION)
        assert scan.excitation_modes[0] == DEFAULT_EXCITATION_MODE, \
            "{}Excitation mode got {} expected {}".format(ASSERTION_ERROR,
                                                          scan.excitation_modes[0], DEFAULT_EXCITATION_MODE)
        assert np.isclose(scan.start_wavelength, DEFAULT_MIN_WAVELENGTH, atol=wavelength_tolerance), \
            "{}Min wavelength got {} expected similar {}".format(ASSERTION_ERROR,
                                                                 scan.start_wavelength, DEFAULT_MIN_WAVELENGTH)
        assert np.isclose(scan.end_wavelength, DEFAULT_MAX_WAVELENGTH, atol=wavelength_tolerance), \
            "{}Max wavelength got {} expected similar {}".format(ASSERTION_ERROR,
                                                                 scan.end_wavelength, DEFAULT_MAX_WAVELENGTH)

        self.log_complete()

    def test_spsc_step_size(self):
        """
        Converted from manual test V5P2-SSYSVRF-15831
        """
        self.log_start("The SPSC measurement shall determine number of steps as (channel max - channel min) / step size")

        channel = 0
        channel_min = 1000
        channel_max = 2000
        spectra_per_position = 1
        step_sizes = [10, 20, 100]

        self.optical_channel_define(channel, channel_min, channel_max)
        for i, step_size in enumerate(step_sizes):
            number_steps = (channel_max - channel_min) / step_size
            self.spsc_scan_and_store_data(channel, SPECTRO_DRY_SCAN, step_size, spectra_per_position)

            assert len(self.scans[i].get_measurements_by_position()) == number_steps, (
                "{}didn't see data for every position, expected {} got {}".format(
                    ASSERTION_ERROR, number_steps, len(self.scans[i].get_measurements_by_position())))
            if step_size == 100:
                self.spsc_scan_and_store_data(channel, SPECTRO_WET_SCAN, step_size, spectra_per_position)

                assert len(self.scans[i+1].get_measurements_by_position()) == number_steps, (
                    "{}didn't see data for every position, expected {} got {}".format(
                        ASSERTION_ERROR, number_steps, len(self.scans[i+1].get_measurements_by_position())))

        self.log_complete()


    def test_spsc_valid_sscparam(self):
        """
            Converted from manual test cases V5P2-SSYSVRF-15841 and V5P2-SSYSVRF-15849
        """
        self.log_start("SPSC Valid excitation times (50000, 0, 100000) and delay times (0, 100000)")

        channel_min = 1500
        channel_max = 2000
        scan_type = SPECTRO_WET_SCAN
        step_size = 100
        spectra_per_position = 3
        indices = [0, 1, 2]
        integration_times = [10, 20, 55]
        delay_times = [99123, 0, 100000]
        excitation_times = [50000, 0, 100000]

        self.optical_channel_define(0, channel_min, channel_max)

        expected_spectra_acquired = ((channel_max - channel_min) / step_size) * spectra_per_position

        for i in indices:
            sscparam_cmd = "INS SSCPARAM {} {} {} {}".format(indices[i], integration_times[i], delay_times[i],
                                                             excitation_times[i])
            self.wait_for_serial_output(SSCPARAM_OK_MESSAGE, wrapped_command=sscparam_cmd,
                                        error_condition=ERROR_BAD_ARGS, test_step=True)

        self.spsc_scan_and_store_data(0, scan_type, step_size, spectra_per_position)

        assert self.scans[-1].begin_position == channel_min, \
            ASSERTION_ERROR + "Begin position is {}, expected {}".format(self.scans[-1].begin_position,
                                                                         channel_min)
        assert self.scans[-1].step_size == step_size, \
            ASSERTION_ERROR + "Step size is {}, expected {}".format(self.scans[-1].step_size, step_size)

        assert self.scans[-1].spectra_per_position == spectra_per_position, \
            ASSERTION_ERROR + "{} Spectra per position, expected {}".format(self.scans[-1].spectra_per_position,
                                                                            spectra_per_position)

        assert self.scans[-1].num_spectra_acquired == expected_spectra_acquired, \
            ASSERTION_ERROR + "Got {} spectra, expected {}".format(self.scans[-1].num_spectra_acquired,
                                                                   expected_spectra_acquired)

        integration_times = [integration_time * 1000 for integration_time in integration_times]  # Convert to us

        assert self.scans[-1].integration_times == integration_times, \
            ASSERTION_ERROR + "Integration times are {}, expected {}".format(self.scans[-1].integration_times,
                                                                             integration_times)

        assert self.scans[-1].excitation_times == excitation_times, \
            ASSERTION_ERROR + "Excitation times are {}, expected {}".format(self.scans[-1].excitation_times,
                                                                            excitation_times)

        assert self.scans[-1].delay_times == delay_times, \
            ASSERTION_ERROR + "Delay times are {}, expected {}".format(self.scans[-1].delay_times,
                                                                       delay_times)

        self.log_complete()

    def test_spsc_bad_args(self):
        scenarios = [
            # V5P2-SSYSVRF-15812
            ("Too many spectra (4)", None, None, SPECTRO_WET_SCAN, 10, 4),
            # V5P2-SSYSVRF-15826
            ("Too many measurements (600)", 0, 3000, SPECTRO_WET_SCAN, 10, 2),
        ]
        self.restart_uut()  # setup to reset channel config
        self.disable_led_check()

        for scenario in scenarios:
            name, channel_min, channel_max, scan_type, step_size, spectra_per_position = scenario
            self.log_start("SPSC bad args test: {}".format(name))

            if channel_min is not None:
                self.optical_channel_define(0, channel_min, channel_max)

            cmd = "INS SPSC 0 {} {} {}".format(scan_type, step_size, spectra_per_position)
            self.wait_for_serial_output(ERROR_BAD_ARGS, test_step=True, wrapped_command=cmd,
                                        error_condition=SPSC_COMMAND_ACCEPTED)
            self.log_complete()
