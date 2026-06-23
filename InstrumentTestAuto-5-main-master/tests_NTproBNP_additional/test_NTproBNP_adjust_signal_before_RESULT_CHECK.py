"""
NT-proBNP Assay Test - Adjust Signals Before RESULT_CHECK

This script defines a test for the NT-proBNP assay that verifies whether the software
applies optical calibration values to adjust optical signals for each channel Before
the RESULT_CHECK command is executed.
It simulates the NT-proBNP assay process
and confirms the adjustment using correction factors stored in instrument memory.

"""
from __future__ import absolute_import
from framework.assay_general.constants import WHOLE_BLOOD_FILTER
from framework.immuno.base_test_NTproBNP import BaseTestNTproBNP


class TestNTproBNPAdjustSignalsBeforeRESULTCHECK(BaseTestNTproBNP):

    def test_NTproBNP_adjust_signals_before_result_check(self):
        """
        Simulated system test for NT-proBNP signal adjustment pre RESULT_CHECK.

        This test progresses through the NT-proBNP assay sequence and verifies that:
        - Optical signals are measured and adjusted using stored calibration factors before
          the sample is mixed with the fluid.
        - A valid result is generated and displayed.

        Test Flow:
            1. Set up NT-proBNP assay with a capillary sample.
            2. Execute the assay sequence to retrieve optical signals before RESULT_CHECK.
            3. Fetch the calibration correction factors from memory.
            4. Validate that the optical signals are adjusted correctly.

        Assertions:
            - A result is generated successfully.
            - Measured signals are adjusted using correction factors.

        Raises:
            AssertionError: If result generation fails or signals are not corrected.

        Note:
            This test does not validate the accuracy of the assay result itself; it focuses on
            the signal adjustment process before the RESULT_CHECK command.
        """

        self.logging.info('*** Test Start: NT-proBNP simulated system test '
                          '- Verifying adjust signals before RESULT_CHECK.')

        self.NTproBNP_setup_with_patient_details(sample='Capillary', ohct_filter=WHOLE_BLOOD_FILTER)

        verdict, optical_signal_list = self.run_NTproBNP_sequence_and_get_optical_values(before_result_check=True)

        self.complete_to_end()

        assert verdict, 'NT-proBNP failed to generate result - Check if QOS is negative.'

        correction_factor = self.get_spectro_corr_fluoro_corr(idx=3)

        self.logging.info("collected_optical_signal_list : {}".format(optical_signal_list))
        self.logging.info("correction_factor : {}".format(correction_factor))

        assert self.verify_adjusted_signal(optical_signal_list,
                                           correction_factor), 'FAIL:Optical signal not corrected.'

        self.logging.info('*** Test Complete: NT-proBNP simulated system test - '
                          'Verifying adjust signals before RESULT_CHECK.')
