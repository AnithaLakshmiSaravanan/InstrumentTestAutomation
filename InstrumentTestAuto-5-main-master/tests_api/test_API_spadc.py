"""
Testing SPADC API command
Created on 01 Dec 2022
@author: SDL

Note
Programmable gain amplifier configuration limits after input of 5, see details here
https://www.ti.com/lit/ds/symlink/ads1014-q1.pdf?ts=1670237506581&ref_url=https%253A%252F%252Fwww.ti.com%252Fproduct%252FADS1014-Q1
"""
from __future__ import absolute_import
import re

from framework.immuno.base_test_immuno import BaseTestImmuno
from framework.immuno.immuno_constants import ERROR_BAD_ARGS
from framework.test.base_constants import TEST_START, TEST_COMPLETE, OK_STATUS

# Input/output values determined through discussion with Alona/Sam, based on previous data, see SIT-371 in Jira.
ADC_MULTIPLIER = 2
LOW_ADC_THRESHOLD = 100
HIGH_ADC_THRESHOLD = 100
WAIT_FOR_LED = 2


class TestApiSpadc(BaseTestImmuno):
    """Test to verify API command SPADC 
    """

    def setup(self):
        # This doesn't need teardown as we reboot anyway
        self.disable_led_check()

    def read_adc(self, cmd_args, expected_string, max_test_timeout_sec=10, check_voltage=False):
        response = self.wait_for_serial_output(wait_for_value=expected_string,
                                               timeout=max_test_timeout_sec,
                                               test_step=True,
                                               wrapped_command='INS SPADC {}'.format(cmd_args))

        if check_voltage:
            pattern = r'ADC Count Value = (\d*)'
            matches = re.search(pattern, response)
            if matches:
                return int(matches.group(1))

    def test_SPADC(self):
        title = "Test SPADC command gives a reading of the photodiode ADC"

        self.logging.info(TEST_START + title)

        # First check for empty bad arg handling
        self.read_adc('', ERROR_BAD_ARGS)

        # Turn on LED and check for high value (V5P2-SSYSREQ-15455/V5P2-SSYSREQ-15456)
        self.set_excitation_enabled_disabled(1)
        self.sleep(WAIT_FOR_LED)
        value = self.read_adc(ADC_MULTIPLIER, OK_STATUS, check_voltage=True)
        assert value > HIGH_ADC_THRESHOLD, "Expected a high ADC value when LED is on, got {}".format(value)

        # Turn off LED and check for low value (V5P2-SSYSREQ-15455/V5P2-SSYSREQ-15456)
        self.set_excitation_enabled_disabled(0)
        self.sleep(WAIT_FOR_LED)
        value = self.read_adc(ADC_MULTIPLIER, OK_STATUS, check_voltage=True)
        assert value < LOW_ADC_THRESHOLD, "Expected a low ADC value when LED is off, got {}".format(value)

        self.logging.info(TEST_COMPLETE + title)
