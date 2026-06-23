"""
Testing CALC_CORRECTION_FACTOR Calculating correction factor when optical signals missing

Created on 3 Sep 2019

@author: TP/DH
"""

from __future__ import absolute_import
from framework.application.application import spectrometer_scan_measurement_parameters, optical_channel_define, \
   scan_spectrometer_channel, calc_correction_factor, spectro_scan_self_tst
from framework.assay_general.constants import OCCONFIG_COMPLETE
from framework.immuno.base_test_immuno import BaseTestImmuno
from framework.immuno.immuno_constants import ERROR_CORRECTION_REF_MISSING


class TestApiCalcCorrectionFactorOptSigMissing(BaseTestImmuno):
    """Test to verify API command CALC_CORRECTION_FACTOR when optical signals missing
    POC-5961
    """

    def test_calculating_correction_factor_when_optical_signal_is_missing(self):
        # Needs Release-CI for the spectro self test to work
        self.log_start("Verify CALC_CORRECTION_FACTOR when optical signals missing", "Release-CI")
        
        self.disable_led_check()
        
        # 1. Power on the instrument.
        # The instrument is powered up and displayed the Login screen.

        # 2. Send the command "INS SPECTRO_SCAN_SELF_TEST" via the console to perform the spectrometer self-test.
        cmd_2 = spectro_scan_self_tst()
        self.wait_for_serial_output("SpectroST: Result: 1 errCode: 0", wrapped_command=cmd_2, test_step=True,
                                    timeout=80, error_condition="ERROR_OBJECT_NOT_READY")

        # 3. Send the command "INS OCCONFIG 0 3800 3950" via the console to set the positions of the optical channels.
        cmd_3 = optical_channel_define(e_channel=0, left_edge=3800, right_edge=3950)
        wait_string = OCCONFIG_COMPLETE
        self.wait_for_serial_output(wait_string, wrapped_command=cmd_3, test_step=True, timeout=25)

        # 4. Send the command "INS SSCPARAM 0 50 2 52 2 540 560" via the console to perform the first spectrometer
        # measurement.
        spectrometer_scan_measurement_parameters(index_number=0, integration_time=50, delay_time=2, excitation_time=52,
                                                 excitation_mode=2, wavelength_min=540, wavelength_max=560)

        # 5. Send the command "INS SSCPARAM 1 20 2 12 2 540 560" via the console to perform the second spectrometer
        # measurement.
        spectrometer_scan_measurement_parameters(index_number=1, integration_time=20, delay_time=2, excitation_time=12,
                                                 excitation_mode=2, wavelength_min=540, wavelength_max=560)

        # 6. Send the command "INS SPSC 0 0 10 2" via the console to perform the wet scan.
        cmd_6 = scan_spectrometer_channel(channel=0, wet_scan=0, step_size=10, spectra_per_position=2)
        complete_msg = "XMSG_COMMAND_COMPLETE, PAYLOAD:{SOURCE:SpectroScan"
        self.wait_for_serial_output(complete_msg, wrapped_command=cmd_6, test_step=True, timeout=30)

        # 7. Send the command "INS SPSC 0 1 10 2" via the console to perform the wet scan.
        cmd_7 = scan_spectrometer_channel(channel=0, wet_scan=1, step_size=10, spectra_per_position=2)
        self.wait_for_serial_output(complete_msg, wrapped_command=cmd_7, test_step=True, timeout=30)

        # 8. Send the command "INS CALC_CORRECTION_FACTOR 0 2 60.0 1 0 0 0" via the console to calculate the correction
        # factor on the channel 0.
        cmd_8 = calc_correction_factor(a_channel=0, correction_type=2, limit=60, waveband_index=1, red_ref_value=0,
                                       slope=0, intercept=0)
        self.wait_for_serial_output(ERROR_CORRECTION_REF_MISSING,
                                    wrapped_command=cmd_8, test_step=True, timeout=30)

        self.log_complete()
