"""
Automation of V5P2-SSYSVRF-6588, check the value of optical correction based on scans is done correctly
"""

from __future__ import absolute_import
import re
import numpy

from framework.assay_general.base_test_general import BaseTestGeneral
from framework.test.base_constants import TEST_START, TEST_COMPLETE

SPSC_RESP = "EVENT:{SOURCE:INS,ID:11,NAME:XMSG_COMMAND_COMPLETE, PAYLOAD:{SOURCE:SpectroScan}}"
SSCPARAM_RESP = "RSP:{TYPE:SSCPARAM, STATUS:OK_STATUS, PAYLOAD:{}}"
CORRECTION_FACTOR_FSTR = r"RSP:{{TYPE:SPECTRO_GET_FLUORO_CORR, STATUS:OK_STATUS, PAYLOAD:{{Correction factor {} = {}"
RE_OSC_RESULT = (r"PAYLOAD:{Previous (?P<prev>[0-9.]+), Correction (?P<corr>[0-9.]+), Offset (?P<offset>[0-9.]+), "
                 r"Updated (?P<updated>[0-9.]+)}")
RE_QOS_RESULT = r"QOS wet: (?P<wet>[0-9.]+) dry: (?P<dry>[0-9.]+).*QOS Optical Signal: (?P<signal>[0-9.]+)"


class TestOpticalSignalCorrectScan(BaseTestGeneral):

    def verify_stored_factors(self, stored_values):
        for index, factor in stored_values.items():
            command = "INS SPECTRO_GET_FLUORO_CORR {}".format(index)
            response = CORRECTION_FACTOR_FSTR.format(index, factor)
            self.wait_for_serial_output(response,
                                        wrapped_command=command,
                                        test_step=True
                                        )

    def test_optical_signal_correct_scan(self):
        title = "Set optical correction and confirm used correctly in scans"
        self.logging.info(TEST_START + title)

        corrections = [
            (1, "0.8"),
            (2, "1.1"),
            (3, "0.5"),
            (4, "1.55"),
            (5, "0.66"),
            (6, "0.5"),
            (1, "0.9"),
        ]
        stored_values = {}
        for index, factor in corrections:
            command = "INS SPECTRO_SET_FLUORO_CORR {} {}".format(index, factor)
            response = CORRECTION_FACTOR_FSTR.format(index, factor).replace("GET", "SET")
            if index > 5:
                response = "RSP:{TYPE:SPECTRO_SET_FLUORO_CORR, STATUS:ERROR_BAD_ARGS, PAYLOAD:{}}"
            else:
                stored_values[index] = factor
            self.wait_for_serial_output(response,
                                        wrapped_command=command,
                                        test_step=True
                                        )

        # Check read back command
        self.verify_stored_factors(stored_values)

        self.restart_uut()

        self.disable_led_check()

        # Confirm stored values survived reset
        self.verify_stored_factors(stored_values)

        self.wait_for_serial_output(
            "RSP:{TYPE:OCCONFIG, STATUS:OK_STATUS, PAYLOAD:{Optical Chanel:0, Left Edge:3800, Right Edge:3950}}",
            wrapped_command="INS OCCONFIG 0 3800 3950",
            test_step=True)
        self.wait_for_serial_output(SSCPARAM_RESP,
                                    wrapped_command="INS SSCPARAM 0 50 2 52 2 540 560",
                                    test_step=True)
        self.wait_for_serial_output(SSCPARAM_RESP,
                                    wrapped_command="INS SSCPARAM 1 20 2 22 2 540 560",
                                    test_step=True)
        self.wait_for_serial_output(SPSC_RESP,
                                    timeout=30,
                                    wrapped_command="INS SPSC 0 0 10 2",
                                    test_step=True
                                    )
        self.wait_for_serial_output(SPSC_RESP,
                                    timeout=30,
                                    wrapped_command="INS SPSC 0 1 10 2",
                                    test_step=True
                                    )
        qos_output = self.wait_for_serial_output("RSP:{TYPE:QOS, STATUS:OK_STATUS, PAYLOAD:{}}",
                                                 wrapped_command="INS QOS 0 0 540 560 2 50 0",
                                                 timeout=30,
                                                 test_step=True)
        match = re.search(RE_QOS_RESULT, qos_output, flags=re.MULTILINE | re.S)
        assert match, "Could not read values from QOS log"
        (wet, dry, signal) = match.groups()

        osc_output = self.wait_for_serial_output("RSP:{TYPE:OPTICAL_SIGNAL_CORRECT, STATUS:OK_STATUS",
                                                 wrapped_command="INS OPTICAL_SIGNAL_CORRECT 1 1 0",
                                                 test_step=True)
        # PAYLOAD:{Previous 0.974131, Correction 0.900000, Offset 0.000000, Updated 1.082368}
        match = re.search(RE_OSC_RESULT, osc_output)
        assert match, "Could not read values from OPTICAL_SIGNAL_CORRECT log"
        (prev, corr, offset, updated) = match.groups()

        calculated = (float(prev) / float(corr)) + float(offset)
        updated = float(updated)
        assert numpy.isclose(calculated, updated, atol=0.0001), (
            "Calculated {} and updated {} values do not match".format(calculated, updated))

        self.logging.info(TEST_COMPLETE + title)
