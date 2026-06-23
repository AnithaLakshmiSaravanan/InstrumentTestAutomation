"""This test verifies that the software uses optical calibration values to adjust the optical signal for each channel
before the FMIX command is executed during the  COVID Antigen/RSV assay.

S-RD-DOUT-00552:  COVID Antigen/RSV assay Processing Specification

"""

from __future__ import absolute_import
from framework.immuno.base_test_covid_antigen_rsv import BaseTestCovidAntiRSV


class TestCovidAntiRSVAdjustSignalsBeforeFMIX(BaseTestCovidAntiRSV):

    def test_covid_anti_RSV_adjust_signals_before_FMIX(self):
        """
Simulated system test for the COVID Antigen/RSV assay - Adjust signals before FMIX command.

This test steps through the entire COVID Antigen/RSV assay testing process, including:
1. The test begins by applying a sample, closing the door, triggering fluid detection points,
   and activating the required illumination profiles.
2. Before the FMIX command, the system measures the optical signals.
3. The software adjusts the signals using optical correction factors stored in the instrument memory.
4. The system proceeds to verify that the optical signals are adjusted correctly.

Assertions:
- The test ensures that the COVID Antigen/RSV assay successfully generates a result.
- It verifies that the optical signals are accurately adjusted using the appropriate correction factors(before the FMIX command is executed).

Notes:
- This test does not validate the final assay result but focuses on confirming that a result is generated
  and that the optical signals are adjusted as expected before the FMIX command is executed.
- A failure to adjust signals correctly may indicate issues with stored correction factors or signal processing logic.

"""


        self.logging.info(
            '*** Test Start: COVID Antigen/RSV simulated system test - Verifying adjust signals before FMIX.'
        )

        self.covid_antigen_rsv_setup_no_patient_details(sample='Nasal')

        verdict, optical_signal_list = self.run_covid_antigen_rsv_sequence_and_get_optical_values(
            before_fmix=True
        )

        self.complete_to_end()

        assert verdict, 'COVID Antigen/RSV failed to generate result - Check if QOS is negative.'

        correction_factor = self.get_spectro_corr_fluoro_corr(idx=3)
        assert self.verify_adjusted_signal(
            optical_signal_list, correction_factor
        ), 'ERROR: Optical signal not corrected.'

        self.logging.info(
            '*** Test Complete: COVID Antigen/RSV simulated system test - Verifying adjust signals before FMIX.'
        )
