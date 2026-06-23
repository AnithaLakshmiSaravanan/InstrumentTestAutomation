"""
Test for D-Dimer assay optical signal adjustment before FMIX.

This test verifies that the software adjusts the optical signals for each channel
using calibration values before the FMIX command is executed during the test process.
"""

from __future__ import absolute_import
from framework.assay_general.constants import WHOLE_BLOOD_FILTER, TEST_SAVE_AND_UPLOAD
from framework.GPIO.servo_driver import set_OHCT_position
from framework.immuno.base_test_ddimer import BaseTestDDimer, ERROR_IMMUNO_PROCESSING, SCRIPT_COMPLETE
from framework.immuno.immuno_constants import SPSC_COMMAND_ACCEPTED, ERROR, QOS_COMMAND, RESULT_CHECK_COMMAND


class TestDdimerAdjustSignalsBeforeFMIX(BaseTestDDimer):

    def run_ddimer_sequence_and_get_optical_values_before_FMIX(self):

        self.wait_for_serial_output(SPSC_COMMAND_ACCEPTED,
                                    timeout=240,
                                    error_condition=ERROR)

        self.wait_for_serial_output(QOS_COMMAND,
                                    test_step=False,
                                    timeout=60)

        output = self.wait_for_serial_output(RESULT_CHECK_COMMAND,
                                             test_step=False,
                                             timeout=30)

        if not output:
            return False, []

        optical_signal_params = self._get_optical_signal_params(output)

        self._simulate_fluid_mov_in_channels_to_target_C()

        # Turn on LEDs for wet spatial spectrometer scan.
        self.wait_for_serial_output(SPSC_COMMAND_ACCEPTED,
                                    timeout=240,
                                    error_condition=ERROR)

        self._turn_on_sample_leds()

        self.wait_for_serial_output(QOS_COMMAND,
                                    test_step=False,
                                    timeout=60)

        self.wait_for_serial_output(SCRIPT_COMPLETE,
                                    timeout=90,
                                    error_condition=ERROR)

        test_complete = self.wait_for_serial_output(TEST_SAVE_AND_UPLOAD,
                                                    timeout=60,
                                                    test_step=False,
                                                    error_condition=ERROR_IMMUNO_PROCESSING)

        set_OHCT_position(1)
        self._turn_off_sample_leds()

        return test_complete, optical_signal_params


    def test_DDIMER_adjust_signals_before_FMIX(self):
        """
        Runs the D-Dimer sequence and captures optical values before the FMIX command.

        This method guides the D-Dimer assay through specific steps, capturing
        optical signal parameters after the QOS command but before the FMIX command.
        It then proceeds to complete the test sequence.

        Returns:
            tuple: A tuple containing a boolean indicating test completion status
                   and a list of optical signal parameters.
        """

        self.logging.info(
            '*** Test Start: DDIMER simulated system test - Verifying DDAP 072 - 079.')

        self.ddimer_setup_no_patient_details(sample='Capillary', ohct_filter=WHOLE_BLOOD_FILTER)

        verdict, optical_signal_list = self.run_ddimer_sequence_and_get_optical_values_before_FMIX()

        self.complete_to_end()

        assert verdict, 'FAIL: DDIMER failed to generate result - Check if QOS is negative.'

        correction_factor = self.get_spectro_corr_fluoro_corr()

        assert self.verify_adjusted_signal(optical_signal_list, correction_factor), 'ERROR: Optical signal not corrected.'

        self.logging.info(
            '*** Test Complete: DDIMER simulated system test - Verifying DDAP 072 - 079.')


