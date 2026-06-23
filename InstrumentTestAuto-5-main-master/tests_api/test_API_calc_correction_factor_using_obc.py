"""
Testing CALC_CORRECTION_FACTOR Calculating correction factor using OBC

Created on 3 Sep 2019

@author: TP/DH
"""

from __future__ import absolute_import

import re

from framework.application.application import spectrometer_scan_measurement_parameters, optical_channel_define, \
    scan_spectrometer_channel, quantify_optical_signal, calc_correction_factor
from framework.assay_general.constants import OCCONFIG_COMPLETE
from framework.immuno.base_test_immuno import BaseTestImmuno


class TestImmunoTC555(BaseTestImmuno):
    """Test to verify
    POC-5961
    """
    @staticmethod
    def _compare_decimal_places(expected, actual, decimal_places=3):
        """
        Compare expected and actual values to determine if they are within a certain tolerance of each other
        :param expected:
        :param actual:
        :param decimal_places: Number of decimal places to compare, after decimal point
        :return: True if the actual value is within the tolerance of the expected value
        """
        e = round(expected, decimal_places)
        a = round(actual, decimal_places)
        return e == a

    def test_calculating_correction_factor_when_qc_plaque_is_missing(self):
        """Test to verify TC 555
        POC-5962
        """
        
        self.disable_led_check()
        
        # 1. Power on the instrument.
        # The instrument is powered up and displayed the Login screen.
        data = [{'e_channel':1, 'left_edge':3800, 'right_edge':3950},
                {'e_channel':2, 'left_edge':3700, 'right_edge':3800}]

        # 2. Send the command "INS OCCONFIG 1 3800 3950" via the console to configure the channel 1.
        cmd_2 = optical_channel_define(e_channel=data[0].get('e_channel'),
                                       left_edge=data[0].get('left_edge'),
                                       right_edge=data[0].get('right_edge'))
        wait_string = OCCONFIG_COMPLETE
        self.wait_for_serial_output(wait_string, wrapped_command=cmd_2, test_step=True, timeout=25)

        # 3. Send the command "INS OCCONFIG 2 3700 3800" via the console to configure the channel 2.
        cmd_3 = optical_channel_define(e_channel=data[1].get('e_channel'),
                                       left_edge=data[1].get('left_edge'),
                                       right_edge=data[1].get('right_edge'))
        wait_string = OCCONFIG_COMPLETE
        self.wait_for_serial_output(wait_string, wrapped_command=cmd_3, test_step=True, timeout=25)

        # 4. Send the command "INS SSCPARAM 0 50 2 52 2 540 560" via the console to perform the first spectrometer
        # measurement.
        cmd_4 = spectrometer_scan_measurement_parameters(index_number=0, integration_time=50, delay_time=2,
                                                         excitation_time=52, excitation_mode=2, wavelength_min=540,
                                                         wavelength_max=560, no_send=True)
        wait_string = "RSP:{TYPE:SSCPARAM, STATUS:OK_STATUS, PAYLOAD:{}}"
        self.wait_for_serial_output(wait_string, wrapped_command=cmd_4, test_step=True, timeout=25)

        # 5. Send the command "INS SSCPARAM 1 20 2 22 2 540 560" via the console to perform the second spectrometer
        # measurement.
        cmd_5 = spectrometer_scan_measurement_parameters(index_number=1, integration_time=20, delay_time=2,
                                                         excitation_time=22, excitation_mode=2, wavelength_min=540,
                                                         wavelength_max=560, no_send=True)
        self.wait_for_serial_output(wait_string, wrapped_command=cmd_5, test_step=True, timeout=25)

        # Handles issue with motor still being busy.
        self.sleep(2.)

        # 6. Send the command "INS SPSC 1 0 10 2" via the console to perform the Dry scan of channel 1.
        cmd_6 = scan_spectrometer_channel(channel=1, wet_scan=0, step_size=10, spectra_per_position=2)
        complete_msg = "XMSG_COMMAND_COMPLETE, PAYLOAD:{SOURCE:SpectroScan"
        self.wait_for_serial_output(complete_msg, wrapped_command=cmd_6, test_step=True, timeout=30)
        
        #Delay as per the D-Dimer Script
        self.sleep(0.5)

        # 7. Send the command "INS SPSC 1 1 10 2" via the console to perform the Wet scan of channel 1.
        cmd_7 = scan_spectrometer_channel(channel=1, wet_scan=1, step_size=10, spectra_per_position=2)
        self.wait_for_serial_output(complete_msg, wrapped_command=cmd_7, test_step=True, timeout=30)

        # 8. Send the command "INS QOS 1 1 540 560 2 3850 3950" via the console to quantify the signal in channel 1.
        cmd_8 = quantify_optical_signal(e_channel=1, wavelength_band_index=1, start_of_band=540, end_of_band=560,
                                        operation=2,
                                        start_pos=self.qos_start_pos_correction(3850, data[0].get('left_edge')),
                                        end_pos=self.qos_stop_pos_correction(3950, data[0].get('right_edge')))
        self.wait_for_serial_output("RSP:{TYPE:QOS, STATUS:OK_STATUS", wrapped_command=cmd_8, test_step=True,
                                    timeout=30)

        # 9. Send the command "INS SPSC 2 0 10 2" via the console to perform the Dry scan of channel 2.
        cmd_9 = scan_spectrometer_channel(channel=2, wet_scan=0, step_size=10, spectra_per_position=2)
        self.wait_for_serial_output(complete_msg, wrapped_command=cmd_9, test_step=True, timeout=30)

        # 10. Send the command "INS SPSC 2 1 10 2" via the console to perform the Wet scan of channel 2.
        cmd_10 = scan_spectrometer_channel(channel=2, wet_scan=1, step_size=10, spectra_per_position=2)
        self.wait_for_serial_output(complete_msg, wrapped_command=cmd_10, test_step=True, timeout=30)

        # 11. Send the command "INS QOS 2 1 540 560 2 3750 3800" via the console to quantify the optical signal in
        # channel 2.
        cmd_11 = quantify_optical_signal(e_channel=2, wavelength_band_index=1, start_of_band=540, end_of_band=560,
                                         operation=2,
                                         start_pos=self.qos_start_pos_correction(3750, data[1].get('left_edge')),
                                         end_pos=self.qos_stop_pos_correction(3800, data[1].get('right_edge')))
        self.wait_for_serial_output("RSP:{TYPE:QOS, STATUS:OK_STATUS", wrapped_command=cmd_11, test_step=True,
                                    timeout=30)

        # 12. Send the command "INS GET_OPTICAL_VALUES" via the console to quantify the optical signal of a
        self.wait_for_serial_output("}}",
                                    wrapped_command="INS GET_OPTICAL_VALUES")

        # 13. Send the command "INS CALC_CORRECTION_FACTOR 1 1 60.0 1 1.125 2" via the console to calculate the optical
        # signal using OBC.
        cmd_13 = calc_correction_factor(a_channel=1, correction_type=1, limit=60.0, waveband_index=1,
                                       red_ref_value=1.125, obc_channel=2)
        ser_out = self.wait_for_serial_output("RSP:{TYPE:CALC_CORRECTION_FACTOR, STATUS:OK_STATUS",
                                              wrapped_command=cmd_13, test_step=True, timeout=30)

        # 14. Verify that the "Correct Optical Value" is calculated by "Optical Val Before Change" multiply by
        # "OBC Correction Factor".
        corrected_optical_value = 0.
        optical_val_before_change = 0.
        obc_correction_factor = 0.
        log_msg_re = re.compile(r"LOG:(.*)= (.*)%?")
        for l in ser_out.split("\n"):
            match_line = log_msg_re.match(l)
            if match_line:
                if "Corrected Optical Value" in match_line.group(1):
                    corrected_optical_value = float(str(match_line.group(2)))
                if "Optical Val Before Change" in match_line.group(1):
                    optical_val_before_change = float(match_line.group(2))
                if "OBC Correction Factor" in match_line.group(1):
                    obc_correction_factor = float(match_line.group(2))

        assert self._compare_decimal_places(optical_val_before_change * obc_correction_factor,
                                            corrected_optical_value, decimal_places=3), \
            "Actual: {} Expected {}".format(corrected_optical_value,
                                            optical_val_before_change * obc_correction_factor)
