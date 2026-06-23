from __future__ import absolute_import
import re

import numpy

from framework.test.test import BaseTestCase

'''
Below script comes straight from manual version of V5P2-SSYSVRF-15143, with INS removed
'''

QOS_SCRIPT = """
OCCONFIG 0 3800 3950
SSCPARAM 0 50 2 52 2 540 560
SSCPARAM 1 20 2 12 2 540 560
SSCPARAM 2 10 2 4 2 540 560
SPSC 0 0 10 3
DELAY 2000
SPSC 0 1 10 3
QOS 0 0 540 545 1 50 50
QOS 0 1 545 550 1 50 50
QOS 0 2 550 555 1 50 50
QOS 0 3 555 560 1 50 50
CHANNEL_SUBTRACTION 0 0 0 2 1 0
"""


class TestChannelSubtraction(BaseTestCase):
    QOS_SIGNAL_REGEXP = r".*QOS Optical Signal:\s+([0-9.-]+)"
    CHANNEL_SUBTRACT_REGEXP = r"RSP:{TYPE:CHANNEL_SUBTRACTION, STATUS:OK_STATUS, PAYLOAD:{(.*)}}"
    FLOAT_PAYLOAD_REGEXP = r"(\S+)\s*=\s*([0-9.-]+)"

    def setup(self):
        """Always run at the start of each test"""
        super(TestChannelSubtraction, self).setup()

    def test_channel_subtraction(self):
        test_purpose = "Channel Subtraction command returns the correct result based on the QOS values"
        self.logging.info(test_purpose + " started")

        self.disable_led_check()
        cmd_list = QOS_SCRIPT.strip().splitlines()
        output = self.execute_script_using_buff_upload(cmd_list=cmd_list)

        # Step 3, find all the QOS optical signals
        qos_optical_signals = re.findall(self.QOS_SIGNAL_REGEXP, output)
        assert len(qos_optical_signals) == 4, "Did not find 4 successful QOS optical signal values"
        self.logging.info("Optical signals {}".format(qos_optical_signals))
        qos_optical_signals = [float(x) for x in qos_optical_signals]

        match = re.search(self.CHANNEL_SUBTRACT_REGEXP, output)
        assert match, "Could not find Channel subtraction result"
        subtraction_info = re.findall(self.FLOAT_PAYLOAD_REGEXP, match.group(1))
        subtraction_info = {str(x): float(y) for x, y in subtraction_info}
        self.logging.info("Subtraction info {}".format(subtraction_info))

        assert subtraction_info["Minuend[0][0]"] == qos_optical_signals[0], "Minuend does not match Qos channel 0"
        assert subtraction_info["Subtrahend[0][2]"] == qos_optical_signals[2], "Subtrahend does not match Qos channel 2"
        assert numpy.allclose([subtraction_info["Result[1][0]"]],
                              [qos_optical_signals[0]-qos_optical_signals[2]]
                              ), 'Result does not match Qos channel difference'

        self.logging.info(test_purpose + " completed")
