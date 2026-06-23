"""
Testing CALC_CORRECTION_FACTOR Calculating correction factor when QC Plaque is missing |QC Plaque - TC 551
Created on 30 Aug 2019
@author: TP/DH

NOTE: This file was never merged to v5/main. Reimplemented 13 Feb 2023 DN
"""

from __future__ import absolute_import
from framework.application.application import (spectrometer_scan_measurement_parameters, optical_channel_define,
   scan_spectrometer_channel, quantify_optical_signal, calc_correction_factor)
from framework.inr.base_test_inr import BaseTestInr
from framework.assay_general.constants import OCCONFIG_COMPLETE, SPEC_SCAN_COMPLETE, QOS_OK_MESSAGE, ERROR_CORRECTION_REF_MISSING


class TestImmunoTC551(BaseTestInr):
    """Test to verify TC 551
    POC-5956
    V5P2-SSYSVRF-6595
    """

    def test_calculating_correction_factor_when_qc_plaque_is_missing(self):

        # 1. Power on the instrument.
        # The instrument is powered up and displayed the Login screen.
        # Disable LED check
        self.disable_led_check()
        
        # 2. Send the command "INS OCCONFIG 0 3800 3950" via the console to set the positions of the optical channels.
        define_optical_chan_cmd = optical_channel_define(e_channel=0, left_edge=3800, right_edge=3950)
        wait_string = OCCONFIG_COMPLETE
        self.wait_for_serial_output(wait_string, wrapped_command=define_optical_chan_cmd, test_step=True, timeout=25)

        # 3. Send the command "INS SSCPARAM 0 50 2 52 2 540 560" via the console to perform the first spectrometer
        # measurement.
        spectrometer_scan_measurement_parameters(index_number=0, integration_time=50, delay_time=2, excitation_time=52,
                                                 excitation_mode=2, wavelength_min=540, wavelength_max=560)

        # 4. Send the command "INS SSCPARAM 1 20 2 12 2 540 560" via the console to perform the second spectrometer
        # measurement.
        spec_scan_param_cmd = spectrometer_scan_measurement_parameters(index_number=1, integration_time=20, delay_time=2,
                                                         excitation_time=12, excitation_mode=2, wavelength_min=540,
                                                         wavelength_max=560)
        # Handles issue with motor still being busy.
        self.sleep(2)

        # 5. Send the command "INS SPSC 0 0 10 2" via the console to perform the dry measurement.
        spec_scan_chan_cmd = scan_spectrometer_channel(channel=0, wet_scan=0, step_size=10, spectra_per_position=2)
        complete_msg = SPEC_SCAN_COMPLETE
        self.wait_for_serial_output(complete_msg, wrapped_command=spec_scan_chan_cmd, test_step=True, timeout=30)

        # Handles issue with motor still being busy.
        self.sleep(2.)

        # 6. Send the command "INS SPSC 0 1 10 2" via the console to perform the wet scan.
        spec_scan_chan_cmd = scan_spectrometer_channel(channel=0, wet_scan=1, step_size=10, spectra_per_position=2)
        self.wait_for_serial_output(complete_msg, wrapped_command=spec_scan_chan_cmd, test_step=True, timeout=30)

        # 7. Send the command "INS QOS 0 1 540 560 0 3850 3950" via the console to quantify the optical signal of a
        # spectrum using Averaging - Subtraction method.
        qos_cmd = quantify_optical_signal(e_channel=0, wavelength_band_index=1, start_of_band=540, end_of_band=560,
                                        operation=0, start_pos=50, end_pos=0)
        self.wait_for_serial_output(QOS_OK_MESSAGE, wrapped_command=qos_cmd, test_step=True,
                                    timeout=30)

        # 8. Send the command "INS CALC_CORRECTION_FACTOR 0 2 60.0 1 0 0 0" via the console to calculate the correction
        # factor on the channel 0.
        calc_correct_factor_cmd = calc_correction_factor(a_channel=0, correction_type=2, limit=60.0, waveband_index=1, red_ref_value=0, slope=0, intercept=0)
        ser_out = self.wait_for_serial_output(ERROR_CORRECTION_REF_MISSING, wrapped_command=calc_correct_factor_cmd, test_step=True, timeout=30)
