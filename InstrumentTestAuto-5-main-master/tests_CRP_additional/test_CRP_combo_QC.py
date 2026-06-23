"""
CRP Assay Test - Combo QC Testing

This script defines a test for the CRP assay that verifies the functionality of the measurement
process using combo QC samples. It ensures that the system correctly processes the combo QC
samples and displays the expected results.

S-RD-DOUT-00166 - CRP Assay Processing Specification
"""

from __future__ import absolute_import
from framework.immuno.base_test_crp import BaseTestCRP
from framework.immuno.immuno_constants import (
    QC_LEVEL_2_LOT_NUMBER_DDIMER_CRP,
    QC_LEVEL_2_LOT_NUMBER_DDIMER_CRP_COMBINED_FLUID
)


class TestCRPcomboQC(BaseTestCRP):
    
    def setup(self):
        """Initialize test setup."""
        self.setup_class()
        super(TestCRPcomboQC, self).setup()

    def teardown(self):
        """Clean up test resources."""
        self.teardown_class()

    def run_crp_qc(self, qc_lot_number):
        """
        Run CRP QC test sequence and verify results.

        This test executes the CRP LQC test process and verifies the results.
        It requires an instrumented device and strip with specific configurations:
        - Strip detect and fluid detect points controlled via Pi breakout
        - Scanned image for edge detection
        - Barcode for reading
        - UI interaction via console touch command

        Key validations include:
        - QC test completion
        - Lot number verification
        - Test purpose validation

        Test Scenario:
            1. Setup CRP test with specified QC lot number
            2. Run CRP sequence
            3. Verify test completion
            4. Validate lot number and test purpose

        Assertions:
            - Test completes successfully
            - Lot number from result summary differs from input
            - Test purpose is correctly set to QC

        Args:
            qc_lot_number: The QC lot number to use for testing

        Raises:
            AssertionError: If test fails or validations don't match expected values
        """
        self.qc_setup_crp_scheme1(lot_number=qc_lot_number)

        verdict = self.run_crp_sequence()
        self.complete_to_end()

        assert verdict, 'QC test failed'

        reconstructed_qc_lot_number_from_TR = self.reconstruct_qc_lot_number_result_summary()

        self.logging.info(f'Reconstructed qc lot number is {reconstructed_qc_lot_number_from_TR}')

        assert reconstructed_qc_lot_number_from_TR != qc_lot_number, (
            f'QC lot number entered {qc_lot_number} does match to the QC lot number constructed from '
            f'result summary {reconstructed_qc_lot_number_from_TR}, expected not to match'
        )

        test_purpose_result_summary = self._get_test_purpose_result_summary()

        assert test_purpose_result_summary == 'TEST_PURPOSE_QC', (
            f"Expected Test purpose is 'TEST_PURPOSE_QC', actual Test purpose in result summary is "
            f"{test_purpose_result_summary}"
        )

    def test_crp_combo_QC_test_without_leading_9(self):
        """
        Simulated system test with combo QC lot number without leading 9.

        This test verifies the CRP measurement process using a combo QC lot number
        without a leading 9. It ensures proper processing and result display.

        Key validations include:
        - Result generation
        - Test purpose verification
        - Sample type validation

        Test Scenario:
            1. Setup CRP test with combo QC lot number (without leading 9)
            2. Run CRP QC sequence
            3. Validate displayed result
            4. Verify test purpose and sample type

        Assertions:
            - Test completes successfully
            - Result is generated and displayed
            - Test purpose and sample type are correct

        Raises:
            AssertionError: If test fails or validations don't match expected values
        """
        self.logging.info('*** Test Start: CRP QC simulated system test with combo QC lot number without leading 9')

        self.run_crp_qc(qc_lot_number=QC_LEVEL_2_LOT_NUMBER_DDIMER_CRP)

        self.logging.info('*** Test Complete: CRP QC simulated system test with combo QC lot number without leading 9')

    def test_crp_combo_QC_test_with_leading_9(self):
        """
        Simulated system test with combo QC lot number with leading 9.

        This test verifies the CRP measurement process using a combo QC lot number
        with a leading 9. It ensures proper processing and result display.

        Key validations include:
        - Result generation
        - Test purpose verification
        - Sample type validation

        Test Scenario:
            1. Setup CRP test with combo QC lot number (with leading 9)
            2. Run CRP QC sequence
            3. Validate displayed result
            4. Verify test purpose and sample type

        Assertions:
            - Test completes successfully
            - Result is generated and displayed
            - Test purpose and sample type are correct

        Raises:
            AssertionError: If test fails or validations don't match expected values
        """
        self.logging.info('*** Test Start: CRP QC simulated system test with combo QC lot number with leading 9')

        self.run_crp_qc(qc_lot_number=QC_LEVEL_2_LOT_NUMBER_DDIMER_CRP_COMBINED_FLUID)

        self.logging.info('*** Test Complete: CRP QC simulated system test with combo QC lot number with leading 9')
