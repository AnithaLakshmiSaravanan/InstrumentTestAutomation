"""
Base utility class to provide spectro-scan behaviour investigation.

The primary beneficiary test case is in scan_leds_and_analysis.py , however this class is intended
for re-use, hence its standing separate.

Developed during the investigation of supporting "5-Minute Covid Assay" aka "Covid Ultra" with High Sensitivity Strip

Covid Ultra channels overlap

Positions of discovered LEDs

            1350      2140      2950     3750
             .         .         .        .
             .         .         .        .
Covid channel edges    .         .        .
             .         .         .        .
        1200 .     1900.     2700.   3500 .   4100
          +--=------+--=------+--=-----+--=-----+


                          ------------     <-- Ultra chan 0
                           .       .       <-- Ultra chans 1 & 2

(zoom)   ______________/              \____________
        /                                          \ 


Covid ultra Channels

        +---[-----]------------------------[---]---+
        .   .     .                        .   .   .
        |   .     .                        .   .   |
Ch 0   2260 .     .                        .   .  3310
            .     .                        .   .
            |     |                        .   .
Ch 1     2322   2398                       .   .
                                           .   .
                                           |   |
Ch 2                                    3162   3238
"""

from __future__ import absolute_import
from framework.GPIO.strip_ctrl import StripCtrl
from framework.test.test import BaseTestCase, CHANNEL_TYPE_WET, CHANNEL_TYPE_DRY
from framework.GPIO.gpio_constants import LED_LOOKUP

from framework.application.application import (
    scan_spectrometer_channel,
    spectrometer_scan_measurement_parameters,
    optical_channel_define,
)
from framework.immuno.immuno_constants import (
    SSCPARAM_OK_MESSAGE,
    SPSC_COMMAND_COMPLETE,
    OCCONFIG_OK_MESSAGE,
    QOS_OK_MESSAGE,
    )

from framework.util import system, math

from unittest import SkipTest
import re


LED_INDICES = [0,1,2,3]

BUILD_IDENTIFIER = "{}-{}".format(
        system.require_env("NODE_NAME"),
        system.require_env("BUILD_ID"),
    )

SPECTRO_LED_ON = system.require_env("SPECTRO_LED_ON", "true").lower() == "true"

""" ========
The following constants are for useful reference, based on external information.
"""

# Values used here are from S-RD-DOUT-00224

INTEGRATION_TIMES = (50, 25, 5) # Default integration times for indices 0, 1, 2 // should NEVER change
NUMBER_OF_SCANS = 1 # 1, 2 or 3


CHANNELS_COVID_NORMAL = [
    (1200, 1900),
    (1900, 2700),
    (2700, 3500),
    (3500, 4100),
]

CHANNELS_COVID_ULTRA = [
    (2260, 3310), # chan 0
    (2322, 2398), # chan 1
    (3162, 3238), # chan 2
]

# Positions of our LEDs as found in one instance by finding peak luminance
# Consider 50 steps back and 50 steps forward as more general LED locations
CHANNELS_LED_DETECTED = [
    (1350-50, 1350+50),
    (2140-50, 2140+50),
    (2950-50, 2950+50),
    (3750-50, 3750+50),
]

WAVELENGTHS_COVID_ULTRA = {
    "green": "526-534", # actual green
    "yellowgreen": "556-564", # kinda green, kinda yellow ...
    "red": "655-663", # actual red; used in Covid Ultra On Board Control
}

# ===============================================================================

def led_indices_as_positions(channels=LED_INDICES):
    """ Get channel positions ("LED_0", "LED_1" ...) from list of ints ("[0, 1, ...]")

    By default, returns positions for all LEDs
    """
    if type(channels) is not list:
        channels = [channels]
    return ["LED_{}".format(x) for x in channels]


def min_step_size(start, end, max_steps=300, default=10):
    """ Given a start and end, calculate a minimum step size, to ensure the max number of resulting steps is under max_steps
    """
    step_size = default
    breadth = int(end)-int(start)
    if breadth/10.0 >= max_steps:
        step_size = int(breadth/max_steps) + 1

    return step_size


class Wavelength(object):
    """ Convenience class to hold wavelength meta information
    in different forms.
    """

    def __init__(self, specstr):
        """
        @param specstr : the wavelength specification string, e.g. "515-540"
        """
        vmin, vmax = specstr.split("-")
        self.min = int(vmin)
        self.max = int(vmax)

        assert self.min < self.max, "ERROR - invalid wavelength range: high and low are swapped - input error?"

        self.steps = list(range(self.min, self.max, 2))

        self.specstr = specstr


class BaseLedScanner(BaseTestCase):

    strip = StripCtrl()
    verbose_spdg = True
    verbose_scan = True

    @classmethod
    def setup_class(cls, **kwargs):
        super(BaseLedScanner, cls).setup_class(**kwargs)
        cls.strip.configure(assay="immuno")
        cls.reset_leds()
        cls.disable_led_check()

    def setup(self):
        super(BaseLedScanner, self).setup()

        # Note - this apparently only turns spectrometer's LED off "for now"
        # When SPSC command is invoked, it honours its scan mode
        self.wait_for_serial_output(
            "RSP:{TYPE:spled, STATUS:OK_STATUS",
            wrapped_command="ins spled 0"
        )


    def teardown(self):
        self.reset_leds()


    def check_to_run(self, var_name):
        """ Checks for an environment variable; if set to anything except "true", raises a SkipTest exception

        This allows a test to be skipped if the corresponding env var is not set.
        This enables parameterized toggles in Jenkins jobs to select the appropriate tests to run
        """
        if system.require_env(var_name, "false").lower() != "true":
            message = "Skipping test for toggle {}".format(var_name)
            self.logging.info(message)
            raise SkipTest(message)


    @classmethod
    def set_led_value(cls, positions, value, delay=1):
        """ Set electronic strip LEDs to a given value

        Positions are string names of LEDs, see led_indices_as_positions()

        @param positions - str or list[str] - a single LED position or a list of positions
        @param value - int/float - value to set
        @param delay - Optional int - time to wait afterwards
        """
        if type(positions) is not list:
            positions = [positions]

        for pos in positions:
            cls.strip.write_pot(LED_LOOKUP[pos], value)
        
        cls.sleep(delay)
    

    @classmethod
    def reset_leds(cls):
        """ Turn off all electronic strip LEDs
        """
        cls.logging.info("Switching off all electronic strip LEDs")
        cls.set_led_value(led_indices_as_positions(LED_INDICES), 0)


    def setup_scan_parameters(self, wavelength):
        """ Set the wavelength for scans using SSCPARAM

        @param wavelength - a Wavelength object.
        """
        # From test_calculating_correction_factor_using_red_fluoro in tests_api/test_API_calc_correction_factor_with_red_fluoro.py
        #  we get an example of setting SSCPARAM and then using SPSC to perform a scan
        # SPSC performs up to three scans - set parameters for each scan in advance

        excitation = 3 if SPECTRO_LED_ON else 0

        for index_num,int_time in enumerate(INTEGRATION_TIMES):
            param_command = spectrometer_scan_measurement_parameters(
                index_number=index_num,
                integration_time=int_time,
                wavelength_min=wavelength.min,
                wavelength_max=wavelength.max,
                excitation_mode=excitation,
                no_send=True)

            self.wait_for_serial_output(SSCPARAM_OK_MESSAGE, wrapped_command=param_command, test_step=True, timeout=10)

    
    def set_scan_channel(self, e_channel, channel_edges):
        """ Set OCCONFIG channel

        @param e_channel - int, the channel index to set, zero-based

        @param channel_edges - tuple(int,int) the start and end spectrometer positions
        """
        # Adapted from framework.immuno.base_test_immuno
        start_edge, end_edge = channel_edges
        cmd = optical_channel_define(e_channel, start_edge, end_edge)

        self.wait_for_serial_output(
            OCCONFIG_OK_MESSAGE,
            wrapped_command=cmd,
            test_step=True,
            timeout=25
        )


    def save_spectrometer_data_to(self, channels, led_val, target_file, wetdry):
        """ Use SPDG command, and get SPDG data for each specified channel

        Returns SPDG data sets, each set is a channel's SPDG data
        Each channel's entry is SPDG data, a list (one entry per spectrometer step) of lists (on entry per wavelength step)

        @param channels : list[int] int indices of channels from 0 to 3

        @param led_val : int, digipot value for LEDs

        @param target_file : str, base name of save-file. If None, no save file is made

        @param wetdry : int, wet or dry scan indicator
        """
        if type(channels) is not list:
            channels = [channels]
        
        spdg_data_sets = []

        for channel in channels:
            _, spdg_data = self.get_spdg(fail_fast=True, verbose=self.verbose_spdg, data_type=5, channel=channel, wet_dry=wetdry)

            # We only wanted output for the first call
            #  to be sure of what we're seeing
            self.verbose_spdg = False
            spdg_data_sets.append(spdg_data)

            if target_file:
                file_name = "spdg-{}-{}.csv".format(BUILD_IDENTIFIER, target_file)
                self.logging.info("Saving SPDG channel {} potval {} to {}".format(channel, led_val, file_name))

                with open(file_name, 'a') as fh:
                    fh.write(". -- Scan on channel {} LED value {}\n".format(channel, led_val))

                self.transpose_spdg(spdg_data, file_name=file_name, mode="a")
        
        return spdg_data_sets


    def plot_spdg_graph(self, spdg_data, target_file, led_val, channel_id, chan_edges, wavelength):
        """ Produce a plot of SPDG data as PNG

        @param spdg_data : list[list[float]] , a list of SPDG data rows, each row containing SPDG data points as floats.

        @param target_file : str, a base file name for the graph, which will be supplemented by the following params information

        @param led_val : int, the digipot value of the LED used (for graph meta)

        @param channel_id : int, channel ID (for graph meta)

        @param chan_edges : tuple(int,int) , edges of the channel (for graph meta)

        @param wavelength : Wavelength (for graph meta)
        """
        plot_filename = "{}/graphs/spdg_{}_{}_chan-{}_{}nm_potval-{}_edges-{}.png".format(
            system.require_env("WORKSPACE"),
            BUILD_IDENTIFIER,
            target_file,
            channel_id,
            wavelength.specstr,
            str(led_val).zfill(3),
            "-".join([str(e) for e in chan_edges])
            )

        spdg_float_data = [math.mean(spdg_set, float) for spdg_set in spdg_data]

        self.logging.info("Producing graph log at {}".format(plot_filename))

        from framework.util import plotting
        plotting.produce_plot(
            spdg_float_data,
            plot_filename,
            title="Channel Def {} @{}nm\npotval={}\n{}".format(channel_id, wavelength.specstr, led_val, system.require_env("NODE_NAME"))
            )


    def perform_scans(self, channels, step_size=10, verbose=False, led_wet_potval=None, wetdry_override=None):
        """ Run SPSC command once for each channel.

        For a meaningful result, you should perform this action twice,
        once as a dry scan with strip LEDs off, once as a wet scan with LEDs on

        channel extents should have already been set via set_scan_channel()
        wavelength range should have already been set via setup_scan_parameters()

        led_wet_potval is used to transition from digipot value 0 to the specified potval, after
         the scan command gets "DARK MEAS COMPLETE".

        @param channels: list[int] channels to scan

        @param step_size: Step size to use. must step the channel extents in 300 steps or fewer

        @param verbose: boolean, if False, silence SPSC output

        @param led_wet_potval: dict{led : potval} a dictionary of LED index to digipot value.
                               If None, the scan is done as a dry scan and no LED is manipulated
                               If set, the scan is done as a wet scan, and the LED is set after dark measurement
        
        @param wetdry_override: int , if not None, set wet/dry scan status to this value
                                instead of inferring it from led_wet_potval
        """
        if type(channels) is not list:
            channels = [channels]
        
        wetdry = CHANNEL_TYPE_WET if led_wet_potval else CHANNEL_TYPE_DRY
        wetdry = wetdry if wetdry_override is None else wetdry_override

        potval_transition = None
        if led_wet_potval:
            potval_transition = {led_indices_as_positions(idx)[0]: val for idx,val in led_wet_potval.items()}

        if not verbose:
            self.logging.info("(silencing main scan output ...)")

        for channel in channels:
            spsc_command = scan_spectrometer_channel(channel, wetdry, spectra_per_position=NUMBER_OF_SCANS, step_size=step_size)

            # Each channel must be scanned separately. As such, we need to reset the LEDs before each scan if a wet scan is being done
            if led_wet_potval:
                self.reset_leds()

            self.wait_for_serial_output("SPSC, STATUS:OK_COMMAND_ACCEPTED", wrapped_command=spsc_command, test_step=True, verbose=True, timeout=1)

            if led_wet_potval:
                self.wait_for_serial_output("SPECTROMETER: DARK MEAS COMPLETE", test_step=True, verbose=True, timeout=10)
                [self.set_led_value(idx, val, delay=0) for idx, val in potval_transition.items()]

            self.wait_for_serial_output(SPSC_COMMAND_COMPLETE, test_step=True, verbose=verbose, timeout=180)

        # Example SPSC output for 1.24 RC4
        """
        Wait_for 60s command called with cmd: INS SPSC 0 1 45 1 and string: SPECTROMETER: DARK MEAS COMPLETE
        INS SPSC 0 1 45 1
        RSP:{TYPE:SPSC, STATUS:OK_COMMAND_ACCEPTED, PAYLOAD:{}}
        LOG: MEAS_STATE_IDLE

        >>> LOG: New position: MOVING

        LOG: New position: UNKNOWN

        LOG: SPECTROMETER: DARK MEAS COMPLETE

        Wait_for found expected item: "SPECTROMETER: DARK MEAS COMPLETE"
        ****  Set L.E.D. channel: 24 output to: 10 ****
        ****  Set L.E.D. channel: 25 output to: 10 ****
        ****  Set L.E.D. channel: 26 output to: 10 ****
        ****  Set L.E.D. channel: 27 output to: 10 ****
        Wait_for 60s called with string: Spectrometer scan Results
        LOG: New position: MOVING

        LOG: New position: UNKNOWN

        LOG: New position: MOVING

        LOG: New position: UNKNOWN

        LOG: New position: MOVING
        """


    def get_QOS(self, channel_idx, wavelength, use_dry_scans=True, band_index=0, operation=6):
        """ Extract QOS result

        Example output (from V5 , 1.24 RC4)

            Wait_for 10s command called with cmd: INS QOS 0 0 640 660 6   and string: TYPE:QOS, STATUS:OK_STATUS
            INS QOS 0 0 640 660 6  

            LOG: QOS wet: 201577.606036 dry: 1489.145294 method: 6 intTime: 50.000000ms
            LOG: QOS wavelength band used 640 - 660: 
            LOG: QOS Optical Signal: 200088.460743 
            RSP:{TYPE:QOS, STATUS:OK_STATUS, PAYLOAD:{}}
            LOG: MEAS_STATE_IDLE

            Wait_for found expected item: "TYPE:QOS, STATUS:OK_STATUS"
        
        QOS values above 10,000 are generally an indication of "positive" results when high luminescence
         is an indicator of positive matches (typically immunology)
        QOS values have been seen to go as low as -150,000 when inadequate illumination has been observed

        @param channel_idx : int, the channel index

        @param wavelength : Wavelength, wl object

        @param use_dry_scans : boolean, whether dry scans were used

        @param band_index : int, data store register for QOS value on meter

        @param operation : int, the QOS operation to use, as documented in (S-RD-DOUT-00024 : QOS command)
        """
        dry_scan_not_used = 0 if use_dry_scans else 1
        command = "INS QOS {} {} {} {} {} 0 0 0 {}".format(channel_idx, band_index, wavelength.min, wavelength.max, operation, dry_scan_not_used)

        qos_data = self.wait_for_serial_output(QOS_OK_MESSAGE, wrapped_command=command, test_step=True, timeout=10, error_condition=["MISSING_SCANNED_DATA", "BAD ARGS"])
        assert qos_data, "Failed to get QOS command output"
        signal_value = None

        for qos_line in system.split_lines(qos_data):
            m = re.match(".*QOS Optical Signal:\s+([0-9.-]+)", qos_line)
            if m:
                signal_value = m.group(1)
                break
        assert signal_value is not None, "QOS was not discovered in output"

        return signal_value
