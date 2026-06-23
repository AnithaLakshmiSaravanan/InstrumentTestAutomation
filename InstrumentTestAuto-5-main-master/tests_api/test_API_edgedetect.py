from __future__ import absolute_import
import re

import numpy

from framework.immuno.base_test_immuno import BaseTestImmuno
from framework.immuno.immuno_constants import ERROR_SPECTROMETER_INVALID_WAVELENGTH
from framework.test.base_constants import TEST_STEP, XMSG_COMMAND_COMPLETE
from tests_basic.basic_constants import ERROR_INVALID_CHANNEL_EDGE_POSITION


WAVELENGTH_OF_INTEREST = 520
SEARCH_START_POS = 1375
SEARCH_END_POS = 1800
SEARCH_STEP_SIZE = 5
POINTS_EACH_SIDE = 5

REGEXP_EDGE = r'RSP:{TYPE:EDGEDETECT, STATUS:OK_STATUS, PAYLOAD:{Updated channel position to (\d+)'


class TestApiEdgedetect(BaseTestImmuno):
    # NB original manual tests were to only run on ultra strips but the checks can be performed with any
    # set of data.

    @classmethod
    def setup_class(cls, **kwargs):
        super(TestApiEdgedetect, cls).setup_class(**kwargs)
        cls.disable_led_check()

    def setup(self):
        self._open_door_and_insert_strip(during_test_workflow=False, scan_lot_file=False)

    def teardown(self):
        self.remove_strip_and_close_door()

    @staticmethod
    def get_data_window(data, points_each_side):
        """ Calculate the set of data point windows used to calculate the slope """
        return [data[i - points_each_side:i + points_each_side] for i in
                range(points_each_side, len(data) - points_each_side)]

    @staticmethod
    def calculate_slopes(data_sets):
        """ Calculate the slope of each set of data points"""
        return [numpy.polyfit(list(range(len(data_set))), data_set, 1)[0] for data_set in data_sets]

    def edge_scan(self, start_pos, end_pos, step_size, start_wavelength=500, end_wavelength=650):
        """
        Do the scan to prepare for finding the edge
        @param start_pos: int: start position for scan
        @param end_pos: int: end position for scan
        @param step_size: int: step size for scan
        @param start_wavelength: int: Wavelength to begin scan from (default 500)
        @param end_wavelength: int: Wavelength to finish scanning (default 650)
        @return: None
        """
        self.logging.info(TEST_STEP + "Set up and run scan")

        self.move_spectrometer_head()
        self.optical_channel_define(0, start_pos, end_pos)
        self.spectrometer_scan_measurement_parameters(0, 50, 2000, 52000,
                                                      2, start_wavelength, end_wavelength)
        self.set_excitation_enabled_disabled(1)
        self.wait_for_serial_output(XMSG_COMMAND_COMPLETE,
                                    wrapped_command="INS DELAY 200;",
                                    timeout=120,
                                    test_step=True)
        self.set_excitation_enabled_disabled(0)
        self.scan_spectrometer_channel(0, 0, step_size, 1)
        self.wait_for_serial_output(XMSG_COMMAND_COMPLETE,
                                    wrapped_command="INS DELAY 500;",
                                    timeout=120,
                                    test_step=True)

    def find_the_edge(self, wavelength=WAVELENGTH_OF_INTEREST, transition=0,
                      range_start=None, range_end=None, expect_error=None):
        """
        Call EDGEDETECT and parse the result
        @param wavelength: int: which wavelength to analyse
        @param transition: int: 0 dark to light, 1 light to dark (default 0)
        @param range_start: Optional int: Optional range the edge can be detected within (start)
        @param range_end: Optional int: Optional range the edge can be detected within (end)
        @param expect_error: Optional str: If set, expected error
        @return: int: edge position
        """
        self.logging.info(TEST_STEP + "Instrument calculates edge")
        log = self.spectrometer_edge_detect(0, wavelength, 0, transition, 0, 0,
                                            range_start, range_end, expect_error)
        if log and not expect_error:
            match = re.search(REGEXP_EDGE, log)
            assert match, "Did not find report of detected edge"
            actual_edge = int(match.group(1))
            return actual_edge

    def test_api_edgedetect(self):
        self.log_start("Test the EDGEDETECT command algorithm")

        self.edge_scan(SEARCH_START_POS, SEARCH_END_POS, SEARCH_STEP_SIZE)
        data = self.get_spdg_for_wavelength(WAVELENGTH_OF_INTEREST)

        actual_edge = self.find_the_edge(WAVELENGTH_OF_INTEREST)

        self.logging.info(TEST_STEP + "Calculate expected value")
        slope_windows = self.get_data_window(data, POINTS_EACH_SIDE)
        slopes = self.calculate_slopes(slope_windows)
        max_slope = max(slopes)
        # Slopes is offset from original data by POINTS_EACH_SIDE
        max_slope_index = slopes.index(max_slope) + POINTS_EACH_SIDE
        # Max slope position is where the edge is thus detected
        max_slope_position = SEARCH_START_POS + (SEARCH_STEP_SIZE * max_slope_index)

        self.logging.info(
            "Max slope {} Slope Index {} Slope Position {} Instrument Result: {}".format(
                max_slope, max_slope_index, max_slope_position, actual_edge))

        assert max_slope_position == actual_edge, \
            "Max slope position expected {} actual {}".format(max_slope_position, actual_edge)

        self.log_complete()

    def test_api_edgedetect_wavelengths(self):
        self.log_start("Test the EDGEDETECT command accepts different wavelengths argument")

        wavelength_set = [510, 640]

        self.logging.info(TEST_STEP + "Try different good wavelengths")
        edge = {}
        self.edge_scan(500, 4100, 15)
        for wavelength in wavelength_set:
            edge[wavelength] = self.find_the_edge(wavelength, transition=1)
        self.logging.info("Edges: {}".format(edge))

        self.logging.info(TEST_STEP + "Try different bad wavelengths")
        self.edge_scan(500, 4100, 15, start_wavelength=550, end_wavelength=600)
        for wavelength in wavelength_set:
            self.find_the_edge(wavelength, expect_error=ERROR_SPECTROMETER_INVALID_WAVELENGTH)

    def test_api_edgedetect_custom_range(self):
        self.log_start("Check for custom range correct and incorrect arguments to EDGEDETECT")

        self.edge_scan(500, 4100, 15)
        detectEdge = self.find_the_edge(WAVELENGTH_OF_INTEREST, transition=1)

        self.logging.info("Detect edge with custom range that surrounds previous edge result")
        self.find_the_edge(WAVELENGTH_OF_INTEREST, transition=1,
                           range_start=detectEdge - 100, range_end=detectEdge + 100)

        self.logging.info("Detect edge with custom range that excludes previous result so we expect an error")
        self.find_the_edge(WAVELENGTH_OF_INTEREST, transition=1,
                           range_start=detectEdge + 200, range_end=detectEdge + 400,
                           expect_error=ERROR_INVALID_CHANNEL_EDGE_POSITION)

        self.log_complete()
