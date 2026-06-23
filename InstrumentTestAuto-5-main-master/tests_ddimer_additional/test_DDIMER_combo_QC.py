"""
Test for D-Dimer assay using a combo QC sample.

This test verifies the D-Dimer LQC process with a combo QC sample type,
ensuring the system correctly handles QC samples and displays expected results.

Reference: S-RD-DOUT-00141 D-Dimer Assay Processing Specification

Ignore this test ,test case is superseded and combo QC not supported with new LCF with only Scheme 2 QC
"""

from __future__ import absolute_import
from framework.immuno.base_test_ddimer import BaseTestDDimer
from framework.immuno.immuno_constants import (QC_LEVEL_2_LOT_NUMBER_DDIMER_CRP,
                                               QC_LEVEL_2_LOT_NUMBER_DDIMER_CRP_COMBINED_FLUID)
from framework.test.nottest import nottest


class Test_DDIMER_combo_QC(BaseTestDDimer):


    def setup(self):
        """Always run at the start of each test"""
        self.setup_class()
        super(Test_DDIMER_combo_QC, self).setup()


    def teardown(self):
        """ Delete lot files from instrument. """
        self.teardown_class()

    # Test is superseded and combo QC not supported with new LCF with only Scheme 2 QC
    @nottest
    def run_ddimer_qc(self, qc_lot_number):
        """
               Simulates a D-Dimer LQC test using a combo QC sample.

               This method verifies the correct processing and handling of combo QC samples,
               ensuring proper QC lot number recording and correct test purpose in the result summary.

               Returns:
                   bool: True if the QC test runs successfully and verifications pass, False otherwise.

               Raises:
                   AssertionError: If the QC test fails, lot numbers don't match as expected,
                                   or the test purpose is incorrect.
               """
        self.qc_setup_ddimer_scheme1(lot_number=qc_lot_number)

        verdict = self.run_ddimer_sequence()

        self.complete_to_end()

        assert verdict, 'FAIL: QC test failed'

        reconstructed_qc_lot_number_from_TR = self.reconstruct_qc_lot_number_result_summary()

        self.logging.info(f'Reconstructed QC lot number is: {reconstructed_qc_lot_number_from_TR}')

        # Updated assertion message to f-string and for multi-line readability
        assert reconstructed_qc_lot_number_from_TR != qc_lot_number, (
            f'QC lot number entered ({qc_lot_number}) does match the QC lot number '
            f'constructed from result summary ({reconstructed_qc_lot_number_from_TR}); '
            f'expected not to match.'
        )

        test_purpose_result_summary = self._get_test_purpose_result_summary()

        assert test_purpose_result_summary == 'TEST_PURPOSE_QC', (
            f"Expected Test purpose is 'TEST_PURPOSE_QC', actual Test purpose in result summary is {test_purpose_result_summary}."
        )



    def test_DDIMER_combo_QC_test_without_leading_9(self):

        self.logging.info(
            '*** Test Start: D-dimer QC simulated system test with combo QC lot number with no leading 9.')

        self.run_ddimer_qc(qc_lot_number=QC_LEVEL_2_LOT_NUMBER_DDIMER_CRP)

        self.logging.info(
            '*** Test Complete: D-dimer QC simulated system test with combo QC lot number with no leading 9.')


    def test_DDIMER_combo_QC_test_with_leading_9(self):
        self.logging.info(
            '*** Test Start: D-dimer QC simulated system test with combo QC lot number with leading 9.')

        self.run_ddimer_qc(qc_lot_number=QC_LEVEL_2_LOT_NUMBER_DDIMER_CRP_COMBINED_FLUID)

        self.logging.info(
            '*** Test Complete: D-dimer QC simulated system test with combo QC lot number with leading 9.')
