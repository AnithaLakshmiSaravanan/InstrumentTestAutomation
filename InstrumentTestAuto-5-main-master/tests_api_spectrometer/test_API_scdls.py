from __future__ import absolute_import
import re

from framework.assay_general.constants import STRIP_INSERTED_ACK, SCRIPT_RUNNER_ERROR
from framework.immuno.base_test_immuno import BaseTestImmuno
from framework.test.base_constants import TEST_STEP, XMSG_COMMAND_COMPLETE, ASSERTION_ERROR
from framework.util.datacheck import all_pairs_match

WAVELENGTH_OF_INTEREST = 520
SEARCH_START_POS = 500
SEARCH_END_POS = 4100
SEARCH_STEP_SIZE = 15

REGEXP_CHANNEL = re.compile(r"Centre Position: (?P<centre>\d+)(\s*Updated channel position to (?P<start>\d+) to (?P<end>\d+))?")


class TestApiScdls(BaseTestImmuno):

    @classmethod
    def setup_class(cls, **kwargs):
        super(TestApiScdls, cls).setup_class(assay='crp', **kwargs)
        cls.disable_led_check()

    def channel_scan(self, channel=0,
                     start_pos=SEARCH_START_POS, end_pos=SEARCH_END_POS, step_size=SEARCH_STEP_SIZE,
                     start_wavelength=500, end_wavelength=650):
        """
        Do the scan to prepare for finding the channel
        @param channel: int: channel to scan
        @param start_pos: int: start position for scan
        @param end_pos: int: end position for scan
        @param step_size: int: step size for scan
        @param start_wavelength: int: Wavelength to begin scan from (default 500)
        @param end_wavelength: int: Wavelength to finish scanning (default 650)
        @return: None
        """
        self.logging.info(TEST_STEP + "Set up and run scan")

        if channel is None:
            channel = 0

        self.move_spectrometer_head()
        self.optical_channel_define(channel, start_pos, end_pos)
        self.spectrometer_scan_measurement_parameters(0, 50, 2000, 52000,
                                                      2, start_wavelength, end_wavelength)
        self.set_excitation_enabled_disabled(1)
        self.wait_for_serial_output(XMSG_COMMAND_COMPLETE,
                                    wrapped_command="INS DELAY 200;",
                                    timeout=120,
                                    test_step=True)
        self.set_excitation_enabled_disabled(0)
        self.scan_spectrometer_channel(channel, 0, step_size, 1)
        self.wait_for_serial_output(XMSG_COMMAND_COMPLETE,
                                    wrapped_command="INS DELAY 500;",
                                    timeout=120,
                                    test_step=True)

    def find_the_channel(self, wavelength=WAVELENGTH_OF_INTEREST, channelHalfWidth=0, channelIndex=None):
        """
        Call SCDLS and parse the result
        @param wavelength: int: which wavelength to analyse
        @param channelHalfWidth: int: Number of steps from the channel centre to each of its edge
        @param channelIndex: Optional int: which channel to write parameters
        @return: dict: 'centre', 'start' and 'end' with values
        """
        cmd = "INS SCDLS 0 {} 0 0 0.7 200 0 {}".format(wavelength, channelHalfWidth)
        if channelIndex is not None:
            cmd += " {}".format(channelIndex)
        else:
            channelIndex = 0
        self.logging.info(TEST_STEP + "Instrument calculates location")
        serial_data = self.wait_for_serial_output("RSP:{TYPE:SCDLS, STATUS:OK_STATUS",
                                                  error_condition="RSP:{TYPE:SCDLS, STATUS:ERROR",
                                                  wrapped_command=cmd
                                                  )
        serial_data += self.wait_for_serial_output("}}")
        assert "Channel {} -> Edge".format(channelIndex) in serial_data, "Expected Channel edge data"
        assert "Channel {} -> Peak".format(channelIndex) in serial_data, "Expected Channel peak data"
        match = re.search(REGEXP_CHANNEL, str(serial_data))
        return match.groupdict()

    def check_channel(self, half_width, channel=None):
        """
        Get channel info and check it is consistent for parameters given
        @param half_width: int: Number of steps from the channel centre to each of its edge
        @param channel: Optional int: which channel to write parameters
        @return: None
        """
        channel_info = self.find_the_channel(WAVELENGTH_OF_INTEREST, half_width, channel)
        self.logging.info("Channel {} half width {} info {}".format(channel, half_width, channel_info))
        if half_width:
            centre = channel_info['centre']
            start = channel_info['start']
            end = channel_info['end']
            assert int(start) == int(centre) - half_width, "Start position not as expected for {}".format(half_width)
            assert int(end) == int(centre) + half_width, "End position not as expected for {}".format(half_width)

    def test_api_scdls_half_width(self):
        self.log_start("Test the SCDLS command uses half-width specified")

        self.channel_scan()
        for half_width in [1, 500]:
            self.check_channel(half_width)
        self.log_complete()

    def test_api_scdls_channel(self):
        self.log_start("Test the SCDLS command accepts blank or channel 0-3")

        args = [
            (100, None),
            (100, 0),
            (0, 1),
            (0, 2),
            (0, 3)
        ]
        for half_width, channel in args:
            self.channel_scan(channel)
            self.check_channel(half_width, channel)

        self.log_complete()

    def test_scdls_no_channel_half_width(self):
        """
        Cover ex manual test cases V5P2-SSYSVRF-14996 and V5P2-SSYSVRF-14997 (now superseded)
        Test will call SCDLS 2x.
        SCDLS 0 is a baseline calculation with only the required parameter (assay 0)
        SCDLS 0 520 0 0 0.7 200 0 0 has default values specified, expected to give the same result as above call.
           Channel half width is 0 so not used.
        """
        CHANNEL_PATTERN = r"(?<=Edge 1 = )(\d+). Edge 2 = (\d+)\s+Channel 0 -> Peak = (\d+)\s+Centre Position: (\d+)"
        HALF_CHANNEL_PATTERN = r"Updated channel position to (\d+) to (\d+)"
        SCRIPT = """
    SPH 0
    OCCONFIG 0 1000 2500
    SSCPARAM 0 50 2000 52000 2 500 550
    SPSC 0 0 15 1
    SCDLS 0
    SCDLS 0 520 0 0 0.7 200 0 0"""

        self.log_start("OCCONFIG channel half width parameter not used when not set and set to 0")
        self.last_serial_data = ""
        self._insert_a_strip(STRIP_INSERTED_ACK)
        output = self.execute_script_using_buff_upload(cmd_list=SCRIPT.splitlines())

        assert SCRIPT_RUNNER_ERROR not in output, ASSERTION_ERROR + "Script encountered an error"

        channel_data = re.findall(CHANNEL_PATTERN, output)
        half_width_matches = re.findall(HALF_CHANNEL_PATTERN, output)

        assert all_pairs_match(zip(channel_data[0], channel_data[1]), 0), (
                ASSERTION_ERROR + "Channels with half width not specified and half width = 0 do not match."
                                  "\nUnspecified: {}\nSpecified {}".format(channel_data[0], channel_data[1]))

        assert not half_width_matches, ASSERTION_ERROR + "Half channel width unexpectedly calculated"


        self.log_complete()
