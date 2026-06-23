"""
Test for Covid Antigen pooled assay - Using a Nasal sample type.

This test verifies that the software adjusts the optical signals for each channel
using calibration values after the FMIX command is executed during the test process.
"""

from __future__ import absolute_import
from framework.immuno.base_test_covid_antigen_pooled import BaseTestCovidAntiPooled


class TestCovidAntiPooledAdjustSignalsAfterFMIX(BaseTestCovidAntiPooled):

    def test_Covid_Anti_pooled_adjust_signals(self):
        """
        Executes the Covid antigen pooled test using nasal swabs and checks for optical signal adjustment.

        This test simulates the antigen testing process with pooled samples.
        It ensures that after the FMIX command,
        the optical signals are adjusted using calibration values stored in the instrument's memory.

        Steps:
          - Set up the antigen test with nasal swab samples.
          - Run the antigen sequence to capture optical signals.
          - Verify that the signals are adjusted with the appropriate correction factors.

        The test will pass if the signals are properly adjusted and a result is generated.

        Raises:
              AssertionError:
              If the test fails to generate a result or if the optical signal is not adjusted correctly.
        """

        self.logging.info(
            '*** Test Start: Covid antigen pooled simulated system test - Verifying adjust signals after FMIX.')

        self.covid_pooled_antigen_setup_no_patient_details(num_of_patients_to_add=2, sample='Nasal')

        verdict, optical_signal_list = self.run_covid_antigen_sequence_and_get_optical_values()

        self.complete_to_end()

        assert verdict, 'COVID antigen pooled test failed to generate result - Check if QOS is negative.'

        correction_factor = self.get_spectro_corr_fluoro_corr(idx=3)

        assert self.verify_adjusted_signal(optical_signal_list, correction_factor), ('ERROR: Optical signal not '
                                                                                     'corrected.')

        self.logging.info(
            '*** Test Complete: Covid antigen pooled simulated system test - Verifying adjust signals after FMIX.')
