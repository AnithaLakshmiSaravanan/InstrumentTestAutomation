"""

Test for Covid Antigen Ultra Pooled assay - Adjust signals after AOS command.

This test verifies that the software uses optical calibration values
to adjust the optical signal for each channel after the AOS command is executed.

"""

from __future__ import absolute_import
from framework.immuno.base_test_covid_antigen_ultra_pooled import BaseTestCovidAntiUltraPooled


class TestCovidAntiUltraPooledAdjustSignalsAfterAOS(BaseTestCovidAntiUltraPooled):

    def test_Covid_Anti_Ultra_Pooled_adjust_signals_after_AOS(self):
        """
        Simulated system test for the Covid Antigen Ultra Pooled assay - Adjust signals after AOS command.

        This test steps through the entire antigen testing process, including
        1. Setting up the instrument with a sample.
        2. Simulating the sample detection and fluid detection stages.
        3. Measuring optical signals before and after mixing.
        4. Applying optical correction factors to the signals after the AOS command.

        The optical signal is measured, and the measured signal is adjusted using the optical correction factors for
        the relevant wavebands, which are stored in the instrument memory.

        This test does not validate the accuracy of the assay result; it merely verifies that the signal
        is adjusted correctly after the AOS command is executed.

        """

        self.logging.info('*** Test Start: Covid Antigen Ultra Pooled simulated system test '
                          '- Verifying adjust signals after AOS')

        self.covid_antigen_ultra_pooled_setup_with_patient_details()

        verdict, optical_signal_list, _, _, _ = self.run_covid_antigen_ultra_pooled_sequence_and_get_optical_values()

        self.complete_to_end()

        assert verdict, 'FAIL: Covid Antigen Ultra Pooled failed to generate result - Check if QOS is negative.'

        correction_factor = self.get_spectro_corr_fluoro_corr(idx=3)

        self.logging.info("collected_optical_signal_list : {}".format(optical_signal_list))
        self.logging.info("correction_factor : {}".format(correction_factor))

        assert self.verify_adjusted_signal(optical_signal_list,
                                           correction_factor), 'FAIL: Optical signal not corrected.'

        self.logging.info('*** Test Complete: Covid Antigen Ultra Pooled simulated system test '
                          '- Verifying adjust signals after AOS.')
