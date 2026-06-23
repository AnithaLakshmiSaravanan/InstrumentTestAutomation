from __future__ import absolute_import
import random
import re

import numpy as np
from numpy.testing import assert_approx_equal
from parameterized import parameterized

from framework.application import application
from framework.application.application import channel_subtraction
from framework.immuno.base_test_immuno import BaseTestImmuno
from framework.immuno.immuno_constants import CHANNEL_0, CHANNEL_1, CHANNEL_2, CHANNEL_3, ERROR_BAD_ARGS, OK_STATUS
from framework.test.base_constants import TEST_STEP, ASSERTION_ERROR



class TestAosCalculation(BaseTestImmuno):
    @classmethod
    def _get_actual_average(cls, cmd_output, waveband, storage_channel):
        line_pattern = r".*channel\s+{}\,\s+waveband\,\s+{}\s+\=\s+(\d+.\d+)".format(storage_channel, waveband)

        match = re.search(line_pattern, cmd_output)
        if match:
            return float(match.group(1))

        return False

    @parameterized.expand([
        # Positive AOS calculation tests
        (
            "TC 598 happy path with 2 channels waveband 0, store result in channel index 0",
            (3, 0, 0),
            "OK_STATUS"
        ),
        (
            "TC 598 happy path with 3 channels waveband 0, store result in channel index 0",
            (7, 0, 0),
            "OK_STATUS"
        ),
        (
            "TC 598 happy path with 4 channels waveband 0, store result in channel index 0",
            (15, 0, 0),
            "OK_STATUS"
        ),
        (
            "TC 598 happy path with 4 channels waveband 0, store result in channel index 1",
            (15, 1, 0),
            "OK_STATUS"
        ),
        (
            "TC 598 happy path with 4 channels waveband 0, store result in channel index 2",
            (15, 2, 0),
            "OK_STATUS"
        ),
        (
            "TC 598 happy path with 4 channels waveband 0, store result in channel index 3",
            (15, 3, 0),
            "OK_STATUS"
        ),
        (
            "TC 598 happy path with 2 channels waveband 1, store result in channel index 0",
            (3, 0, 1),
            "OK_STATUS"
        ),
        (
            "TC 598 happy path with 3 channels waveband 1, store result in channel index 0",
            (7, 0, 1),
            "OK_STATUS"
         ),
        (
            "TC 598 happy path with 4 channels waveband 1, store result in channel index 0",
            (15, 0, 1),
            "OK_STATUS"
        ),
        (
            "TC 598 happy path with 4 channels waveband 1, store result in channel index 1",
            (15, 1, 1),
            "OK_STATUS"
        ),
        (
            "TC 598 happy path with 4 channels waveband 1, store result in channel index 2",
            (15, 2, 1),
            "OK_STATUS"
        ),
        (
            "TC 598 happy path with 4 channels waveband 1, store result in channel index 3",
            (15, 3, 1),
            "OK_STATUS"
        )
    ])
    def test_cmd_calculate_aos(self, _test_purpose, cmd_args, aos_response):
        """
        CHANNEL_SUBTRACTION channel_a waveband_a channel_b waveband_b channel_result waveband_result [slope_1 slope_2 intercept_1 intercept_2]
        AOS channelBitfield outputChannelIndex wavebandIndex [variationLimit]
        """
        self.log_start("V5P2-SSYSVRF-9460 AOS Test: {}".format(_test_purpose))
        CHANNELS = [CHANNEL_0, CHANNEL_1, CHANNEL_2, CHANNEL_3]
        WAVEBANDS = list(range(0, 4))

        channels_to_average = self._extract_channel_list_from_mask(cmd_args[0])
        aos_result_channel = cmd_args[1]
        aos_waveband_index = cmd_args[2]
        aos_input_values = []

        self.logging.info(TEST_STEP + "Setup: populate test data to be averaged by AOS")
        # These values would be the results of QOS calculations in a real test, each stored at a channel, waveband index
        test_data = [847.32, 423.87, 98.15, 765.00, 321.64, 555.21, 678.99, 999.43, 234.56, 123.78, 567.01,
                     876.23, 100.98, 456.12, 789.34, 345.67]
        random.shuffle(test_data)

        for band in WAVEBANDS:
            chans = []
            for channel in CHANNELS:
                result_chan_wb = test_data.pop()
                chans.append(result_chan_wb)
                cmd = channel_subtraction(channel_a=3, waveband_a=3, channel_b=3, waveband_b=3, channel_result=channel,
                                          waveband_result=band, slope_1=0, slope_2=0, intercept_1=0,
                                          intercept_2=result_chan_wb)
                self.wait_for_serial_output(OK_STATUS, wrapped_command=cmd, error_condition=ERROR_BAD_ARGS,
                                            test_step=True)
            aos_input_values.append(chans)

        self.logging.info(TEST_STEP + "Calculate expected result for AOS based on shuffled test_data")
        expected_result = np.mean([aos_input_values[aos_waveband_index][channel] for channel in channels_to_average])

        self.logging.info(TEST_STEP + "Setup: Verify values are stored in the instrument")
        self.logging.info("*** Setup values (should match below): {}".format(aos_input_values))
        self.wait_for_serial_output(
            '}}',
            wrapped_command=application.get_optical_values(),
            test_step=False,
            error_condition="",
            timeout=25
        )

        self.logging.info(TEST_STEP + "Execute AOS command")
        output = self.wait_for_serial_output(
            aos_response,
            wrapped_command=application.calculate_aos(*cmd_args),
            test_step=False,
            error_condition="",
            timeout=25
        )
        assert aos_response in output

        self.logging.info(TEST_STEP + "Retrieve AOS result from channel {}".format(aos_result_channel))
        output = self.wait_for_serial_output(
            '}}',
            wrapped_command=application.get_optical_values(),
            test_step=True
        )
        actual_result = self._get_actual_average(output, waveband=aos_waveband_index, storage_channel=aos_result_channel)

        assert_approx_equal(actual_result, expected_result, significant=5, verbose=True,
                            err_msg="{}Expected {}, got {} for AOS result".format(ASSERTION_ERROR, expected_result,
                                                                                  actual_result),
                            )

        self.log_complete()
