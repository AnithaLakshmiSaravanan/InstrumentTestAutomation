"""
Test for D-Dimer assay optical signal variation.

This test verifies that the instrument generates an error if any channel's
final quantified optical signal deviates by more than 33.2% from the mean
of results across all channels.

Reference: S-RD-DOUT-00141 D-dimer Assay Proc Spec.
"""

from __future__ import absolute_import
import re

from framework.assay_general.constants import (WHOLE_BLOOD_FILTER, SCRIPT_COMPLETE, TEST_SAVE_AND_UPLOAD, ANIM_MIN_WAIT)
from framework.immuno.base_test_ddimer import BaseTestDDimer
from framework.immuno.immuno_constants import (SPSC_COMMAND_ACCEPTED, ERROR, QOS_COMMAND,
                                               ERROR_AOS_BEYOND_ALLOWED_VARIATION_LIMIT,
                                               LED_AS_WHITE_VALUE_0, LED_AS_WHITE_VALUE_1,
                                               LED_AS_WHITE_VALUE_2, LED_AS_WHITE_VALUE_3)

DROP = 20

LED_VARYING_INTENSITY = [LED_AS_WHITE_VALUE_0, LED_AS_WHITE_VALUE_1,
                         LED_AS_WHITE_VALUE_2-DROP, LED_AS_WHITE_VALUE_3]

VARIATION_LIMIT = 33.2
AOS_COMMAND_END = 'AOS variationLimit'


class TestDdimerDifferenceInSignals(BaseTestDDimer):

        
    def _run_ddimer_sequence_with_varying_optical_signal(self):
        """
        Runs the D-Dimer sequence with simulated optical signal variations.

        This method simulates varying optical signal intensities across channels
        during the D-Dimer assay and monitors for related serial output commands.

        Returns:
            tuple: (bool, str) A tuple where the boolean indicates the test completion
                   status, and the string contains relevant AOS command output.
        """
        
        self.wait_for_serial_output(SPSC_COMMAND_ACCEPTED,
                                    timeout=240,
                                    error_condition=ERROR)
        
        self._turn_on_low_sample_leds()
        
        self.wait_for_serial_output(QOS_COMMAND,
                                    test_step=False,
                                    timeout=60)
        
        self._simulate_fluid_mov_in_channels_to_target_C()

        # Turn on LEDs for wet spatial spectrometer scan.
        self.wait_for_serial_output(SPSC_COMMAND_ACCEPTED,
                                    timeout=240,
                                    error_condition=ERROR)

        self._turn_on_varying_intensity_sample_leds(LED_VARYING_INTENSITY)

        self.wait_for_serial_output(QOS_COMMAND,
                                    test_step=False,
                                    timeout=60)
        
        output = self.wait_for_serial_output(AOS_COMMAND_END,
                                             test_step=False,
                                             timeout=15)
        
        self.wait_for_serial_output(SCRIPT_COMPLETE,
                                    timeout=90,
                                    error_condition=ERROR)

        test_complete = self.wait_for_serial_output(TEST_SAVE_AND_UPLOAD,
                                                    timeout=60,
                                                    test_step=False,
                                                    error_condition=ERROR_AOS_BEYOND_ALLOWED_VARIATION_LIMIT)

        return test_complete, output
    
    
    def _verify_over_33_percent_difference_in_optical_signals(self, output):
        """
        Verifies if the difference in optical signals exceeds 33.2%.

        This test parses AOS values from the provided output, calculates
        the mean-to-max and mean-to-min variations, and checks if either
        exceeds the defined variation limit.

        Args:
            output (str): The serial output string containing AOS data.

        Returns:
            bool: True if the variation exceeds 33.2%, False otherwise.
        """
        get_AOS_value = r"AOS opticalSigValue: (\d+.\d*)"
        get_AOS_average = r"AOS average:(\d+.\d*),"
        get_AOS_variation = r"AOS meanToMaxOptSignalVariation:(\d+.\d*), meanToMinOptSignalVariation:(\d+.\d*)"
        AOS_values = []
        
        output_lines = output.replace("\r", "").split("\n") 
        
        for line in output_lines:
            if 'AOS opticalSigValue' in line:
                m = re.search(get_AOS_value, line)
                if m:
                    AOS_value = float(m.group(1))
                    AOS_values.append(AOS_value)
            if 'AOS average' in line:
                m = re.search(get_AOS_average, line)
                if m:
                    AOS_average = float(m.group(1))
            if 'AOS mean' in line:
                m = re.search(get_AOS_variation, line)
                if m:
                    AOS_max_var_uut = float(m.group(1))
                    AOS_min_var_uut = float(m.group(2))
        
        max_AOS_signal = max(AOS_values)
        min_AOS_signal = min(AOS_values)
        
        mean_to_max_var = ((max_AOS_signal - AOS_average)/AOS_average)*100.0
        mean_to_min_var = ((AOS_average - min_AOS_signal)/AOS_average)*100.0
        
        self.logging.info(f'TEST MeanToMaxVar: {mean_to_max_var} and MeanToMinVar: {mean_to_min_var}')
        self.logging.info(f'UUT MeanToMaxVar: {AOS_max_var_uut} and MeanToMinVar: {AOS_min_var_uut}')
        return mean_to_max_var > VARIATION_LIMIT or mean_to_min_var > VARIATION_LIMIT
    
    
    def test_DDIMER_difference_in_signals_over_33_percent(self):
        """
               Validate instrument behavior when optical signals exceed variation limits.

               This test simulates the D-Dimer process with intentionally varied optical
               signals to ensure the instrument correctly identifies and reports an error
               if the deviation from the mean exceeds 33.2% for any channel.

               Raises:
                   AssertionError: If the expected error is not detected, or if the
                                   calculated signal difference does not exceed the limit.
               """

        
        self.logging.info(
            '*** Test Start: DDIMER simulated system test - Verifying DDAP 117.')

        self.ddimer_setup_no_patient_details(sample='Capillary', ohct_filter=WHOLE_BLOOD_FILTER)
        
        verdict, AOS_signal_output = self._run_ddimer_sequence_with_varying_optical_signal()

        self.sleep(ANIM_MIN_WAIT)

        self.clear_error_and_complete_to_end()

        assert not verdict, 'FAIL: DDIMER failed to generate result - Check if QOS is negative.'

        assert self._verify_over_33_percent_difference_in_optical_signals(
            AOS_signal_output), 'FAIL: Difference does not exceed 33.2% variation limit'

        self.logging.info(
            '*** Test Complete: DDIMER simulated system test - Verifying DDAP 117.')



