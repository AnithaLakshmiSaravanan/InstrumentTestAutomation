from __future__ import absolute_import
import re

from framework.assay_general.constants import QOS_OK_MESSAGE
from framework.immuno.immuno_constants import QOSNP_OK_MESSAGE
from framework.test.test import BaseTestCase

'''
Below scripts come straight from manual version of V5P2-SSYSVRF-15899
'''

QOS_SCRIPTS = [
"""
DISABLE_LED_CHECK
OCCONFIG 0 3800 3950
OCCONFIG 1 3800 3950
OCCONFIG 2 3800 3950
OCCONFIG 3 3800 3950
SSCPARAM 0 50 2 52 2 540 560
SPSC 0 0 10 3
SPSC 0 1 10 3
SPSC 1 0 10 3
SPSC 1 1 10 3
SPSC 2 0 10 3
SPSC 2 1 10 3
SPSC 3 0 10 3
SPSC 3 1 10 3
QOS 0 0 540 560 1 50 50 100 1 0 0
QOS 1 0 540 560 1 50 50 100 1 0 0
QOS 2 0 540 560 1 50 50 100 1 0 0
QOS 3 0 540 560 1 50 50 100 1 0 0
QOSNP 0 0 0 555
QOSNP 1 0 0 555
QOSNP 2 0 0 555
QOSNP 3 0 0 555
""",
"""
DISABLE_LED_CHECK
OCCONFIG 0 3800 3950
OCCONFIG 1 3800 3950
OCCONFIG 2 3800 3950
OCCONFIG 3 3800 3950
SSCPARAM 0 50 2 52 2 540 560
SPSC 0 0 10 3
SPSC 0 1 10 3
SPSC 1 0 10 3
SPSC 1 1 10 3
SPSC 2 0 10 3
SPSC 2 1 10 3
SPSC 3 0 10 3
SPSC 3 1 10 3
QOS 0 0 540 560 1 50 50 100 0 0 0
QOS 1 0 540 560 1 50 50 100 0 0 0
QOS 2 0 540 560 1 50 50 100 0 0 0
QOS 3 0 540 560 1 50 50 100 0 0 0
QOSNP 0 0 0 555
QOSNP 1 0 0 555
QOSNP 2 0 0 555
QOSNP 3 0 0 555
""",
"""
DISABLE_LED_CHECK
OCCONFIG 0 3800 3950
OCCONFIG 1 3800 3950
OCCONFIG 2 3800 3950
OCCONFIG 3 3800 3950
SSCPARAM 0 50 2 52 2 540 560
SPSC 0 0 10 3
SPSC 0 1 10 3
SPSC 1 0 10 3
SPSC 1 1 10 3
SPSC 2 0 10 3
SPSC 2 1 10 3
SPSC 3 0 10 3
SPSC 3 1 10 3
QOS 0 0 540 560 1 50 50 100 1
QOS 1 0 540 560 1 50 50 100
QOS 2 0 540 560 1 50 50 100
QOS 3 0 540 560 1 50 50 100
""",
"""
DISABLE_LED_CHECK
OCCONFIG 0 3800 3950
OCCONFIG 1 3800 3950
OCCONFIG 2 3800 3950
OCCONFIG 3 3800 3950
SSCPARAM 0 50 2 52 2 540 560
SPSC 0 0 10 3
SPSC 0 1 10 3
SPSC 1 0 10 3
SPSC 1 1 10 3
SPSC 2 0 10 3
SPSC 2 1 10 3
SPSC 3 0 10 3
SPSC 3 1 10 3
QOS 0 0 540 560 1 50 50 100
QOS 1 0 540 560 1 50 50 100 1
QOS 2 0 540 560 1 50 50 100 1
QOS 3 0 540 560 1 50 50 100 1
""",

    ]


class TestIgnoreDryScanTransient(BaseTestCase):
    QOS_SIGNAL_REGEXP = r".*QOS Optical Signal:\s+([0-9.-]+)"
    QOSNP_SIGNAL_REGEXP = r".*QOSNP Optical Signal:\s+([0-9.-]+)"

    def setup(self):
        '''Always run at the start of each test'''
        super(TestIgnoreDryScanTransient, self).setup()

    def test_ignoredryscan_transient(self):
        test_purpose = "Confirm ignoreDryScan arg does not persist"
        self.logging.info(test_purpose + " started")

        for cmd_str in QOS_SCRIPTS:
            cmd_list = cmd_str.strip().splitlines()

            output = self.execute_script_using_buff_upload(cmd_list=cmd_list)

            matches = re.findall(QOS_OK_MESSAGE, output)
            assert len(matches) == 4, "Did not find 4 successful QOS statuses"
            matches = re.findall(self.QOS_SIGNAL_REGEXP, output)
            assert len(matches) == 4, "Did not find 4 successful QOS optical signal values"
            if "QOSNP" in cmd_str:
                matches = re.findall(QOSNP_OK_MESSAGE, output)
                assert len(matches) == 4, "Did not find 4 successful QOSNP statuses"
                matches = re.findall(self.QOSNP_SIGNAL_REGEXP, output)
                assert len(matches) == 4, "Did not find 4 successful QOSNP optical signal values"

        self.logging.info(test_purpose + " completed")
