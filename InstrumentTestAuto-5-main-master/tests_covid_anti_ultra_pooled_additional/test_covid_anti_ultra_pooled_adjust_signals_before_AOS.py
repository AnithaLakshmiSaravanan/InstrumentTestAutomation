"""
Test for Covid Antigen Ultra Pooled assay - Adjusting signals before AOS command.

This test verifies that the instrument processes signals from all channels before
mixing the fluid sample with the AOS command.
Subsequently, the instrument adjusts the quantified signals from all channels using
optical correction factors relevant to the waveband, which are stored in the instrument's memory.

"""
from __future__ import absolute_import
from framework.immuno.base_test_covid_antigen_ultra_pooled import BaseTestCovidAntiUltraPooled


class TestCovidAntiUltraPooledAdjustSignalsBeforeAOS(BaseTestCovidAntiUltraPooled):

    def test_Covid_Anti_Ultra_Pooled_adjust_signals_before_AOS(self):
        """
        Simulated system test for the Covid Antigen Ultra Pooled assay - Adjust signals before AOS command.

        This test steps through the antigen testing process up to the point of
        measuring and adjusting the optical signals.
        The process includes:
        1. Setting up the instrument with a nasal sample.
        2. Simulating sample detection and fluid detection.
        3. Measuring optical signals before the sample is mixed with AOS.
        4. Adjusting the measured signals using optical correction factors stored in instrument memory.

        The optical signal is measured, and the measured signal is adjusted using the optical correction factors for
        the relevant wavebands, which are stored in the instrument memory.

        This test does not validate the accuracy of the assay result;
        it merely verifies that the signal is correctly adjusted before executing the AOS command.

        """

        self.logging.info('*** Test Start: Covid Antigen Ultra Pooled simulated system test - '
                          'Verifying adjust signals before AOS.')

        self.covid_antigen_ultra_pooled_setup_with_patient_details()

        verdict, optical_signal_list, _, _, _ = self.run_covid_antigen_ultra_pooled_sequence_and_get_optical_values(
            before_AOS=True)

        self.complete_to_end()

        assert verdict, 'FAIL: Covid Antigen Ultra Pooled failed to generate result - Check if QOS is negative.'

        correction_factor = self.get_spectro_corr_fluoro_corr(idx=3)

        self.logging.info("collected_optical_signal_list : {}".format(optical_signal_list))
        self.logging.info("correction_factor : {}".format(correction_factor))

        assert self.verify_adjusted_signal(optical_signal_list,
                                           correction_factor), 'FAIL :Optical signal not corrected.'

        self.logging.info('*** Test Complete: Covid Antigen Ultra Pooled'
                          ' simulated system test - Verifying adjust signals before AOS.')
