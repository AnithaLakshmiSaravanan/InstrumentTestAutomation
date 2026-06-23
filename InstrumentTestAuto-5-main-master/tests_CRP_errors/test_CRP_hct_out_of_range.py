'''Test for CRP assay - HCT Out of Range Validation.

This test verifies that the instrument correctly handles cases where the measured HCT value
does not match the selected sample type. The test ensures proper error handling and test
abortion when HCT values are out of the expected range.

Key Features:
- Validates HCT range checking for different sample types (Capillary, Venous, Plasma, QC)
- Verifies error handling and test abortion behavior
- Ensures proper error message display

Reference: S-RD-DOUT-00166 CRP Assay Proc Spec
'''

from __future__ import absolute_import
from framework.assay_general.constants import (WHOLE_BLOOD_FILTER, PLASMA_FILTER, FINGER_STICK_BLOOD,
                                               VENOUS_BLOOD, PLASMA, ERROR_CODE_INVALID_SAMPLE, LIQUID_CONTROL)
from framework.immuno.base_test_crp import BaseTestCRP


class TestCRPHctOutOfRange(BaseTestCRP):
    
    @classmethod
    def setup_class(cls):
        """Initialize test class setup
        """
        pass  # Performed as part of "test setup"

    @classmethod
    def teardown_class(cls, format_sd=True):
        """Clean up test class resources."""
        pass  # Performed as part of "test teardown"

    def setup(self):
        """Initialize test setup for each test method."""
        super(TestCRPHctOutOfRange, self).setup_class()
        super(TestCRPHctOutOfRange, self).setup()

    def teardown(self):
        """Clean up resources after each test method."""
        super(TestCRPHctOutOfRange, self).teardown_class(format_sd=False)

    def test_crp_out_of_range_capillary(self):
        """Verify HCT range validation for capillary blood samples.

        This test verifies that the instrument correctly detects and handles cases where
        the measured HCT value is outside the expected range for capillary blood samples.

        Steps:
            1. Setup CRP test with capillary blood sample type
            2. Configure test to expect HCT failure
            3. Verify error detection and handling
            4. Validate error message and sample type

        Expected Results:
            - System should detect HCT out of range condition
            - Appropriate error message should be displayed
            - Test should be aborted
            - Error code should match expected sample type
        """
        self.logging.info('*** Test Start: CRP simulated system test - HCT out of range - Capillary.')

        self.crp_setup_with_patient_details(sample='Capillary',
                                            ohct_filter=PLASMA_FILTER,
                                            expect_hct_fail=True)

        verdict = self.wait_for_serial_output(ERROR_CODE_INVALID_SAMPLE, timeout=30)

        self.catch_and_clear_hematocrit_out_of_range_error()

        self.complete_to_end()

        assert verdict, 'ERROR: Invalid sample error not found'

        assert self._verify_sample_type_and_error_code(ERROR_CODE_INVALID_SAMPLE,
                                                       FINGER_STICK_BLOOD), 'ERROR: Failed to verify Sample type and Error Code.'

        self.logging.info('*** Test Complete: CRP simulated system test - HCT out of range - Capillary.')

    def test_crp_out_of_range_venous(self):
        """Verify HCT range validation for venous blood samples.

        This test verifies that the instrument correctly detects and handles cases where
        the measured HCT value is outside the expected range for venous blood samples.

        Steps:
            1. Setup CRP test with venous blood sample type
            2. Configure test to expect HCT failure
            3. Verify error detection and handling
            4. Validate error message and sample type

        Expected Results:
            - System should detect HCT out of range condition
            - Appropriate error message should be displayed
            - Test should be aborted
            - Error code should match expected sample type
        """
        self.logging.info('*** Test Start: CRP simulated system test - HCT out of range - Venous.')

        self.crp_setup_with_patient_details(sample='Venous',
                                            ohct_filter=PLASMA_FILTER,
                                            expect_hct_fail=True)

        verdict = self.wait_for_serial_output(ERROR_CODE_INVALID_SAMPLE, timeout=30)

        self.catch_and_clear_hematocrit_out_of_range_error()

        self.complete_to_end()

        assert verdict, 'ERROR: Invalid sample error not found'

        assert self._verify_sample_type_and_error_code(ERROR_CODE_INVALID_SAMPLE,
                                                       VENOUS_BLOOD), 'ERROR: Failed to verify Sample type and Error Code.'

        self.logging.info('*** Test Complete: CRP simulated system test - HCT out of range - Venous.')

    def test_crp_out_of_range_plasma(self):
        """Verify HCT range validation for plasma samples.

        This test verifies that the instrument correctly detects and handles cases where
        the measured HCT value is outside the expected range for plasma samples.

        Steps:
            1. Setup CRP test with plasma sample type
            2. Configure test to expect HCT failure
            3. Verify error detection and handling
            4. Validate error message and sample type

        Expected Results:
            - System should detect HCT out of range condition
            - Appropriate error message should be displayed
            - Test should be aborted
            - Error code should match expected sample type
        """
        self.logging.info('*** Test Start: CRP simulated system test - HCT out of range - Plasma.')

        self.crp_setup_with_patient_details(sample='Plasma',
                                            ohct_filter=WHOLE_BLOOD_FILTER,
                                            expect_hct_fail=True)

        verdict = self.wait_for_serial_output(ERROR_CODE_INVALID_SAMPLE, timeout=30)

        self.catch_and_clear_hematocrit_out_of_range_error()

        self.complete_to_end()

        assert verdict, 'ERROR: Invalid sample error not found'

        assert self._verify_sample_type_and_error_code(ERROR_CODE_INVALID_SAMPLE,
                                                       PLASMA), 'ERROR: Failed to verify Sample type and Error Code.'

        self.logging.info('*** Test Complete: CRP simulated system test - HCT out of range - Plasma.')

    def test_crp_out_of_range_qc(self):
        """Verify HCT range validation for quality control samples.

        This test verifies that the instrument correctly detects and handles cases where
        the measured HCT value is outside the expected range for quality control samples.

        Steps:
            1. Setup CRP test with QC sample type
            2. Configure test to expect HCT failure
            3. Verify error detection and handling
            4. Validate error message and sample type

        Expected Results:
            - System should detect HCT out of range condition
            - Appropriate error message should be displayed
            - Test should be aborted
            - Error code should match expected sample type
        """
        self.logging.info('*** Test Start: CRP simulated system test - HCT out of range - QC.')

        self.qc_setup_crp_scheme2(ohct_filter=WHOLE_BLOOD_FILTER, expect_hct_fail=True)

        verdict = self.wait_for_serial_output(ERROR_CODE_INVALID_SAMPLE, timeout=30)

        self.catch_and_clear_hematocrit_out_of_range_error()

        self.complete_to_end()

        assert verdict, 'ERROR: Invalid sample error not found'

        assert self._verify_sample_type_and_error_code(ERROR_CODE_INVALID_SAMPLE,
                                                       LIQUID_CONTROL), 'ERROR: Failed to verify Sample type and Error Code.'

        self.logging.info('*** Test Complete: CRP simulated system test - HCT out of range - QC.')
