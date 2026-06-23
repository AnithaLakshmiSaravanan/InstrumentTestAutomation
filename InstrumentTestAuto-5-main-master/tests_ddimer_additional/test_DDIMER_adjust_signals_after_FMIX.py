"""
Test for D-Dimer assay optical signal adjustment after FMIX.

This test verifies that the software adjusts the optical signals for each channel
using calibration values after the FMIX command is executed during the test process.
"""

from __future__ import absolute_import
from framework.assay_general.constants import WHOLE_BLOOD_FILTER
from framework.immuno.base_test_ddimer import BaseTestDDimer


class TestDdimerAdjustSignalsAfterFMIX(BaseTestDDimer):


    def test_DDIMER_adjust_signals(self):
        """
        Validates D-Dimer optical signal adjustment after the FMIX command.

        This test verifies that after the FMIX command, the optical signals
        for each channel are correctly adjusted using calibration values stored
        in the instrument's memory for a capillary sample.

        Raises:
            AssertionError: If the test fails to generate a result, or if the
                            optical signals are not adjusted correctly.
        """
        self.logging.info(
            '*** Test Start: DDIMER simulated system test - Verifying DDAP 108 - 115.')

        self.ddimer_setup_no_patient_details(sample='Capillary', ohct_filter=WHOLE_BLOOD_FILTER)

        verdict, optical_signal_list = self.run_ddimer_sequence_and_get_optical_values()

        self.complete_to_end()

        assert verdict, 'FAIL: DDIMER failed to generate result - Check if QOS is negative.'

        correction_factor = self.get_spectro_corr_fluoro_corr()

        assert self.verify_adjusted_signal(optical_signal_list, correction_factor), 'FAIL: Optical signal not corrected.'

        self.logging.info(
            '*** Test Complete: DDIMER simulated system test - Verifying DDAP 108 - 115.')


