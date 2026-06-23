"""
Manual > Automated Test Conversion Notes
Some of these test cases had more checks than others (such as SPDG values) so they all have all checks now.
* V5P2-SSYSVRF-15811 covers V5P2-SSYSREQ-15192 Number Of Spectra Per Position parameter.  Default 3, 2 and 1 accepted, 4
  invalid so returns bad args. Covered by test_ssc_valid_args, test_ssc_invalid_args and test_ssc_no_args.
* V5P2-SSYSVRF-15810 covers V5P2-SSYSREQ-15190 Number Of Spectra Acquired numberOfPositions * numberOFSpectraPerPosition,
  covered by test_ssc_valid_args and test_ssc_invalid_args.  Values:
  |Positions | Spectra |
  |300       |1        |
  |150       |2        |
  |100       |3        |
  |99        |3        |
  |301       |1        |
  |151       |2        |
  |101       |3        |
* V5P2-SSYSVRF-15804 covers V5P2-SSYSREQ-15182 Number Of Positions parameter. Valid values = [100, 1]
  Invalid values = [-1, 500, 301]. covered by test_ssc_valid_args and test_ssc_invalid_args.
* V5P2-SSYSVRF-15805 covers V5P2-SSYSREQ-15184 & V5P2-SSYSREQ-15185 Start Position parameter.
  Valid values = [-150, 4390 (with step size 10)] Invalid values = [-151, 4401]. Covered by test_ssc_valid_args and
  test_ssc_invalid_args.
* V5P2-SSYSVRF-15799 = test_ssc_no_args (very similar to manual test steps).
* V5P2-SSYSVRF-15794 = test_ssc_scan_buffer (very similar to manual test steps).
* V5P2-SSYSVRF-9745 = test_ssc_sscparam (very similar to manual test steps).
"""
from __future__ import absolute_import
import numpy
from parameterized import parameterized

from framework.application.application import spectrometer_scan_measurement, get_scan_data
from framework.assay_general.constants import ADMIN_PWD, HOME_SCREEN_INDICATOR

from framework.immuno.immuno_constants import SPSC_COMMAND_COMPLETE, ERROR_BAD_ARGS, SPATIAL_SCAN, SPECTRO_DRY_SCAN, \
    SPECTRO_WET_SCAN, SSCPARAM_OK_MESSAGE, ERROR_NO_SPDG_DATA
from framework.test.base_constants import ASSERTION_ERROR, XMSG_COMMAND_COMPLETE, TEST_STEP
from tests_api_spectrometer.base_test_spectrometer import BaseTestSpectrometer, DEFAULT_STEP_SIZE, \
    DEFAULT_BEGIN_POSITION, DEFAULT_NUM_POSITIONS, DEFAULT_SPECTRA_PER_POSITION, DEFAULT_INTEGRATION_TIMES, \
    DEFAULT_MAX_WAVELENGTH, DEFAULT_MIN_WAVELENGTH, DEFAULT_EXCITATION_MODE


# Define positive test scenarios, all arguments are valid
SUCCESS_SCENARIOS = [
    # Name, Start Position in Steps, Number of Positions, Number of Spectra per Position
    ("Minimum beginPos, maximum Positions, minimum Spectra", -150, 300, 1),
    ("Maximum beginPos, valid Positions, valid Spectra, maximum Spectra Acquired", 4390, 1, 2),
    ("valid beginPos, valid Positions, valid Spectra, maximum Spectra Acquired", 0, 150, 2),
    ("valid beginPos, valid Positions, maximum Spectra, maximum Spectra Acquired", 300, 100, 3),
    ("valid beginPos, valid Positions, maximum Spectra", 1000, 99, 3),
]

# Define tests where arguments are invalid, error expected.
INVALID_ARGS_SCENARIOS = [
    # Name, Start Position in Steps, Number of Steps, Number of Spectra per Position, Expected Error
    ("Too many positions, 500 > 300 (maximum)", -50, 500, 1, ERROR_BAD_ARGS),
    ("151 positions, 2 spectra per position = 302 measurements. > maximum 300.", 0, 151, 2, ERROR_BAD_ARGS),
    ("101 positions, 3 spectra per position = 303 measurements. > maximum 300.", 100, 101, 3, ERROR_BAD_ARGS),
    ("Too many spectra per position, 4 > 3 (maximum)", 200, 70, 4, ERROR_BAD_ARGS),
    ("Negative number of positions, -1", 0, -1, 1, ERROR_BAD_ARGS),
    ("Begin position below minimum of -150, -151", -151, 200, 1, "ERROR_MOTOR_BAD_POSITION"),
    ("Begin position above maximum of 4400, 4401", 4401, 50, 3, "ERROR_MOTOR_BAD_POSITION"),
]

SSC_HELP = ("SSC : Usage : SSC [beginPosInSteps] [numberOfSteps] [stepSizeInSteps] [numberOfSpectraPerPosition] "
            "[highToLowIntegrationTimes] [numberOfDummyScans]")

class TestApiSSC(BaseTestSpectrometer):
    """
    Test to verify API command SSC.  See S-RD-DOUT-00224 Instrument Embedded Application APIs for details.
    """
    @classmethod
    def setup_class(cls, **kwargs):
        super(TestApiSSC, cls).setup_class()
        cls.do_login(ADMIN_PWD)  # log in so test can be started & cancelled from home screen per test

    def setup(self):
        super(TestApiSSC, self).setup()
        self.disable_led_check()

    def teardown(self):
        self.move_spectrometer_head()

    def initiate_patient_tst(self):
        # start a patient test, so we can use the teardown of cancel test to reset spectrometer
        self.wake_screen()
        self._select_patient_test_from_home_screen()
        self.touch_ui_object(self.po.shared_objects.next_button)
        self._confirm_patient_no_details()
        self.wait_for_serial_output("LOG: MEAS_STATE_TEST_PREPARE")

    @parameterized.expand(INVALID_ARGS_SCENARIOS)
    # relies on being run first so the buffer isn't populated by another test
    def test_1_ssc_invalid_args(self, _test_purpose, begin_position, num_positions, num_spectra_per_position,
                                expected_error):
        self.log_start(_test_purpose)
        cmd = spectrometer_scan_measurement(begin_position, DEFAULT_STEP_SIZE, num_positions, num_spectra_per_position)
        ssc_output = str(self.wait_for_serial_output(expected_error, wrapped_command=cmd, test_step=True,
                                                     error_condition=SPSC_COMMAND_COMPLETE))
        if expected_error == ERROR_BAD_ARGS:
            assert SSC_HELP in ssc_output, ASSERTION_ERROR + "Help message not found after SSC called with invalid args"

        self.wait_for_serial_output(ERROR_NO_SPDG_DATA, test_step=True, error_condition=XMSG_COMMAND_COMPLETE,
                                    wrapped_command=get_scan_data(SPATIAL_SCAN, 0, SPECTRO_DRY_SCAN))

        self.log_complete()

    def test_ssc_default_values(self):
        """
        Converted from manual tests V5P2-SSYSVRF-15799 & V5P2-SSYSVRF-15836. When SSC command is called with no
        arguments, default values are used.
        """
        self.log_start("SSC called with no arguments uses default values")

        self.ssc_scan_and_store_data()

        assert self.scans[0].begin_position == DEFAULT_BEGIN_POSITION, (
                ASSERTION_ERROR + "Begin position mismatch: {}".format(self.scans[0].begin_position))
        assert self.scans[0].number_steps == DEFAULT_NUM_POSITIONS, (
                ASSERTION_ERROR + "Steps mismatch: {}".format(self.scans[0].number_steps))
        assert self.scans[0].step_size == DEFAULT_STEP_SIZE, (
                ASSERTION_ERROR + "Step size mismatch: {}".format(self.scans[0].step_size))
        assert self.scans[0].spectra_per_position == DEFAULT_SPECTRA_PER_POSITION, \
            ASSERTION_ERROR + "Spectra mismatch: {}".format(self.scans[0].spectra_per_position)

        assert tuple(self.scans[0].integration_times) == DEFAULT_INTEGRATION_TIMES, (
                ASSERTION_ERROR + "Integration times not as expected, got {}".format(self.scans[0].integration_times))

        for int_time in DEFAULT_INTEGRATION_TIMES:
            measurements = self.scans[0].get_measurements_by_position(int_time)
            assert len(measurements) == DEFAULT_NUM_POSITIONS, (
                    "{}didn't see data for every position, expected {} got {}".format(ASSERTION_ERROR,
                                                                                      DEFAULT_NUM_POSITIONS,
                                                                                      len(measurements)))

        self.log_complete()

    def test_ssc_scan_buffer(self):
        """
        Converted from manual test V5P2-SSYSVRF-15794.
        When performing a fluorophore optical sensor scan command across a region (SSC), the results shall be assigned
        to channel 1 (index 0), dry scan
        """
        self.log_start("Spectro measurements assigned to channel 1 (index 0) by default")

        self.initiate_patient_tst()  # Setup step so we have a fresh spectrometer buffer

        self.logging.info(TEST_STEP + "Check no measurements in channel 0 wet and dry buffers before scan is performed")
        for scan_type in [SPECTRO_DRY_SCAN, SPECTRO_WET_SCAN]:
            self.wait_for_serial_output(ERROR_NO_SPDG_DATA,  test_step=True, error_condition=XMSG_COMMAND_COMPLETE,
                                        wrapped_command=get_scan_data(SPATIAL_SCAN, 0, scan_type))

        self.ssc_scan_and_store_data()

        self.logging.info(TEST_STEP + "Verify scan data is in the buffer for dry scan, channel 0)")
        for int_time in DEFAULT_INTEGRATION_TIMES:
            measurements = self.scans[0].get_measurements_by_position(int_time)
            assert len(measurements) == DEFAULT_NUM_POSITIONS, (
                "{}didn't see data for every position, expected {} got {}".format(ASSERTION_ERROR,
                                                                                  DEFAULT_NUM_POSITIONS,
                                                                                  len(measurements)))

        self.logging.info(TEST_STEP + "Verify scan data is NOT in the buffer for wet scan, channel 0")
        self.wait_for_serial_output(ERROR_NO_SPDG_DATA, test_step=True, error_condition=XMSG_COMMAND_COMPLETE,
                                    wrapped_command=get_scan_data(SPATIAL_SCAN, 0, SPECTRO_WET_SCAN))

        self.logging.info(TEST_STEP + "Verify scan data is NOT in the buffer for dry scan, channels 1-3")
        for channel_idx in range(1, 4):
            self.wait_for_serial_output(ERROR_NO_SPDG_DATA, test_step=True, error_condition=XMSG_COMMAND_COMPLETE,
                                        wrapped_command=get_scan_data(SPATIAL_SCAN, channel_idx, SPECTRO_DRY_SCAN))

        # Teardown: disable the spectro LED and cancel test to reset spectrometer buffer
        self.set_excitation_enabled_disabled(0)
        self.wake_screen()
        self._cancel_running_test(HOME_SCREEN_INDICATOR)

        self.log_complete()

    def test_ssc_sscparam(self):
        """
        Covers manual test V5P2-SSYSVRF-15844.
        """
        self.log_start("SSC uses parameters set by SSCPARAM command")
        wavelength_max = 650
        scenarios = [
            {
                'num_positions': "",
                'spectra_per_position': "",
                'sscparams': [
                    # index, integration time, delay, excitation time, excitation mode, wavelength min, wavelength max
                    [0, 50.0, 2000, 100000, '', '', ''],
                ],
            },
            {
                'num_positions': "",
                'spectra_per_position': "",
                'sscparams': [
                    # index, integration time, delay, excitation time, excitation mode, wavelength min, wavelength max
                    [0, 50.0, 2000, 50000, '', '', ''],
                ],
            },
            {
                'num_positions': 10,
                'spectra_per_position': 3,
                'sscparams': [
                    # index, integration time, delay, excitation time, excitation mode, wavelength min, wavelength max
                    [0, 50.0, 20, 52, 1, 500, wavelength_max],
                    [1, 40.0, 0, 12, 3, 600, wavelength_max],
                    [2, 60.0, 30, 4, 2, 649, wavelength_max]
                ],
            },
        ]
        for scenario in scenarios:
            sscparam_cmds = ["INS SSCPARAM {} {} {} {} {} {} {}".format(*sscparam) for sscparam in scenario['sscparams']]
            self.logging.info(TEST_STEP + "Set spectrometer scan parameters using SSCPARAM for spectra 0-2")
            for cmd in sscparam_cmds:
                self.wait_for_serial_output(SSCPARAM_OK_MESSAGE, wrapped_command=cmd, test_step=True,
                                            error_condition=ERROR_BAD_ARGS)

            self.logging.info(TEST_STEP + "Send SSC command")
            self.ssc_scan_and_store_data(start_position=100, step_size=DEFAULT_STEP_SIZE,
                                         num_of_positions=scenario['num_positions'],
                                         num_of_spectra_per_pos=scenario['spectra_per_position'])

            if not scenario['num_positions']:  # Expect default values if not provided
                scenario['num_positions'] = DEFAULT_NUM_POSITIONS
                scenario['spectra_per_position'] = DEFAULT_SPECTRA_PER_POSITION
                scenario['sscparams'][0][6] = DEFAULT_MAX_WAVELENGTH
                scenario['sscparams'][0][5] = DEFAULT_MIN_WAVELENGTH
                scenario['sscparams'][0][4] = DEFAULT_EXCITATION_MODE

                self.ssc_scan_and_store_data()

            assert numpy.isclose(self.scans[-1].end_wavelength, scenario['sscparams'][0][6], atol=1), \
                ASSERTION_ERROR + "End wavelength is {}, expected {}".format(self.scans[-1].end_wavelength,
                                                                             scenario['sscparams'][0][6])

            for i, sscparam in enumerate(scenario['sscparams']):
                assert numpy.isclose(self.scans[-1].start_wavelengths[i], sscparam[5], atol=1), \
                    ASSERTION_ERROR + "Start wavelength is {}, expected {}".format(self.scans[-1].start_wavelengths[i],
                                                                                   sscparam[5])

                assert self.scans[-1].excitation_modes[i] == sscparam[4], (
                    ASSERTION_ERROR + "Excitation mode is {}, expected {}".format(self.scans[-1].excitation_modes[i],
                                                                                  sscparam[4]))
                assert self.scans[-1].excitation_times[i] == sscparam[3], (
                        ASSERTION_ERROR + "Excitation time is {}, expected {}".format(self.scans[-1].excitation_times[i],
                                                                                      sscparam[3]))
                assert self.scans[-1].delay_times[i] == sscparam[2], (
                        ASSERTION_ERROR + "Delay time is {}, expected {}".format(self.scans[-1].delay_times[i],
                                                                                 sscparam[2]))

                assert self.scans[-1].integration_times[i] == sscparam[1] * 1000, \
                    ASSERTION_ERROR + "Integration time is {}, expected {}".format(self.scans[-1].integration_times[i],
                                                                                   sscparam[1] * 1000)

            self.log_complete()

    @parameterized.expand(SUCCESS_SCENARIOS)
    def test_ssc_valid_args(self, _test_purpose, begin_position, num_positions, num_spectra_per_position):
        self.log_start(_test_purpose)

        self.initiate_patient_tst()  # Setup step so we have a fresh spectrometer buffer

        self.ssc_scan_and_store_data(start_position=begin_position, step_size=DEFAULT_STEP_SIZE,
                                     num_of_positions=num_positions, num_of_spectra_per_pos=num_spectra_per_position)

        assert self.scans[0].begin_position == begin_position, (
                ASSERTION_ERROR + "Begin position is {}, expected {}".format(self.scans[0].begin_position,
                                                                             begin_position))
        assert self.scans[0].number_steps == num_positions, (
                ASSERTION_ERROR + "Num Steps is {}, expected {}".format(self.scans[0].number_steps, num_positions))
        assert self.scans[0].step_size == DEFAULT_STEP_SIZE, (
                ASSERTION_ERROR + "Step size is {}, expected {}".format(self.scans[0].step_size, DEFAULT_STEP_SIZE))
        assert self.scans[0].spectra_per_position == num_spectra_per_position, \
            ASSERTION_ERROR + "Spectra per pos is {}, expected {}".format(self.scans[0].spectra_per_position,
                                                                          num_spectra_per_position)

        assert len(self.scans[0].integration_times) == num_spectra_per_position, (
                ASSERTION_ERROR + "Got {} integration times, expected {}".format(len(self.scans[0].integration_times),
                                                                                 num_spectra_per_position))

        for i in range(0, num_spectra_per_position):
            measurements = self.scans[0].get_measurements_by_position(DEFAULT_INTEGRATION_TIMES[i])
            assert len(measurements) == num_positions, (
                    "{}didn't see data for every position, expected {} got {}".format(ASSERTION_ERROR,
                                                                                      num_positions,
                                                                                      len(measurements)))

        # Teardown: disable the spectro LED and cancel test to reset spectrometer buffer
        self.set_excitation_enabled_disabled(0)
        self.wake_screen()
        self._cancel_running_test(HOME_SCREEN_INDICATOR)

        self.log_complete()
