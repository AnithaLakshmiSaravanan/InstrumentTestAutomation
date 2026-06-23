"""
Test for Covid Antigen Ultra assay - Using a Nasal sample type.

This test validates the process of averaging optical signals for channels 1 and 2
using the appropriate AOS command during the Covid Antigen Ultra assay.

Reference: S-RD-DOUT-00690 - SARS-CoV-2 Ag Ultra Assay Processing Specification

"""

from __future__ import absolute_import
from framework.immuno.base_test_covid_antigen_ultra import BaseTestCovidAntiUltra


class TestCovidAntiUltraAverageSignals(BaseTestCovidAntiUltra):

    def test_Covid_Anti_Ultra_average_signals(self):
        """
        Covid Antigen Ultra simulated system test for averaging optical signals.

        This test verifies that the instrument accurately averages the optical signals
        from channels 1 and 2, using the AOS (Average Optical Signal) commands
        (AOS 3 0 0 30) and (AOS 3 1 1 30).

        The process includes::
         1. Prepare the UUT (Unit Under Test) to measure the Covid Antigen Ultra using a nasal sample.
         2. Apply the sample, close the door, simulate fluid detection and suitable illumination profiles are provided.
         3. AOS calculations for channels 1 and 2 are averaged and verified.

        """

        self.logging.info(
            '*** Test Start: Covid Antigen Ultra simulated system test - Verifying the AOS command.')

        self.covid_antigen_ultra_setup_no_patient_details(sample='Nasal')

        verdict, _, AOS_CH1, AOS_CH2, before_AOS_output = self.run_covid_antigen_ultra_sequence_and_get_optical_values(
            before_AOS=True)

        self.complete_to_end()

        assert verdict, 'FAIL: Covid Antigen Ultra failed to generate result - Check if QOS is negative.'

        channels_for_AOS = [1, 2]

        optical_signal_list_AOS_waveband1 = self._get_covid_ultra_optical_signal_params(before_AOS_output,
                                                                                        channels_list=channels_for_AOS,
                                                                                        waveband=0)

        optical_signal_list_AOS_waveband2 = self._get_covid_ultra_optical_signal_params(before_AOS_output,
                                                                                        channels_list=channels_for_AOS,
                                                                                        waveband=1)

        final_raw_signal_calculated_waveband_1 = round(
            self.get_average_of_optical_signals(optical_signal_list_AOS_waveband1), 2)

        final_raw_signal_calculated_waveband_2 = round(
            self.get_average_of_optical_signals(optical_signal_list_AOS_waveband2), 2)

        self.logging.info("calculated raw signal average for wave_band 1 : {}; for wave_band 2 : {}"
                          .format(final_raw_signal_calculated_waveband_1, final_raw_signal_calculated_waveband_2))

        AOS_waveband1_uut = round(self._get_covid_ultra_AOS_average_UUT(AOS_CH1), 2)
        AOS_waveband2_uut = round(self._get_covid_ultra_AOS_average_UUT(AOS_CH2), 2)

        self.logging.info("AOS averages from UUT for waveband 1: {}; for waveband 2: {}"
                          .format(AOS_waveband1_uut, AOS_waveband2_uut))

        assert final_raw_signal_calculated_waveband_1 == AOS_waveband1_uut, ("FAIL: Calculated average for AOS 3 0 0 "
                                                                             "30 : {} does not match with result from"
                                                                             " uut {}".format(
            final_raw_signal_calculated_waveband_1, AOS_waveband1_uut))

        assert final_raw_signal_calculated_waveband_2 == AOS_waveband2_uut, ("FAIL: Calculated average for AOS 3 1 1 "
                                                                             "30: {} does not match with result from "
                                                                             "uut {}".format(
            final_raw_signal_calculated_waveband_2, AOS_waveband2_uut))

        self.logging.info(
            '*** Test Complete: Covid Antigen Ultra simulated system test - Verifying the AOS command')
