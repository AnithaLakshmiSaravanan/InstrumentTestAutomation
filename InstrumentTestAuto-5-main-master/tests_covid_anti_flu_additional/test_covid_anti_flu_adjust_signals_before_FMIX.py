"""
This test verifies that the software uses optical calibration values to adjust the optical signal for each channel
before the FMIX command is executed during a COVID Antigen/Flu assay.
S-RD-DOUT-00355 - SARS-CoV-2 Ag & Flu A/B Assay Processing Specification
"""

from __future__ import absolute_import
from framework.immuno.base_test_covid_antigen_flu import BaseTestCovidAntiFlu


class TestCovidAntiFluAdjustSignalsBeforeFMIX(BaseTestCovidAntiFlu):


    def test_covid_anti_flu_adjust_signals_before_FMIX(self):
        """
                  Simulated system test for the COVID Antigen/Flu assay - Adjust signals before FMIX command.

                  This test steps through the entire antigen testing process, including
                  1. The test proceeds by applying a sample, closing the door, triggering fluid detection points,
                     and activating the necessary illumination profiles.
                  2. Before the FMIX command, the system measures the optical signals.
                  3. The software adjusts the signals using stored optical correction factors for the specific wavebands.
                  4. The system completes the process, and the test verifies that the optical signals were adjusted correctly.


              Assertions:
                  - The test ensures that the COVID Antigen/Flu assay process successfully generates a result.
                  - It verifies that the optical signals are correctly adjusted using the appropriate correction factors.

              Notes:
                  - This test does not validate the assay result but focuses on confirming that a result is generated
                    and that the optical signals are adjusted as expected.

                  """

        self.logging.info(
            '*** Test Start: Covid Antigen/Flu simulated system test')

        self.covid_antigen_flu_setup_no_patient_details(sample='Nasal')

        verdict, optical_signal_list = self.run_covid_antigen_flu_sequence_and_get_optical_values(before_fmix=True)

        self.complete_to_end()

        assert verdict, 'Covid Antigen/Flu failed to generate result - Check if QOS is negative.'

        correction_factor = self.get_spectro_corr_fluoro_corr(idx=3)

        assert self.verify_adjusted_signal(optical_signal_list,
                                           correction_factor), 'ERROR:Optical signal not corrected.'

        self.logging.info(
            '*** Test Complete: Covid Antigen/Flu simulated system test - Verifying adjust signals before FMIX')
