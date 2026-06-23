'''Test for HbA1c assay - HCT Out of Range Validation.

This test verifies that the instrument correctly handles cases where the measured HCT value
does not match the selected sample type. The test ensures proper error handling and test
abortion when HCT values are out of the expected range.

Key Features:
- Validates HCT range checking for different sample types (Capillary, Venous, Plasma, QC)
- Verifies error handling and test abortion behavior
- Ensures proper error message display

Reference: S-RD-DOUT-00693  HbA1c Assay Proc Spec
'''

from __future__ import absolute_import
from framework.assay_general.TR_File import TestResultFile
from framework.assay_general.TR_List import TestResultList
from framework.assay_general.constants import (WHOLE_BLOOD_FILTER, PLASMA_FILTER, FINGER_STICK_BLOOD,
                                               VENOUS_BLOOD, LIQUID_CONTROL,
                                               ERROR_OPTICAL_HB_INVALID_SAMPLE_APPLIED, ERROR_CODE_INVALID_SAMPLE)
from framework.immuno.base_test_hba1c import BaseTestHbA1c


class TestHbA1cHctOutOfRange(BaseTestHbA1c):

    @classmethod
    def setup_class(cls):
        pass  # Performed as part of "test setup"


    @classmethod
    def teardown_class(cls, format_sd=True):
        pass  # Performed as part of "test teardown"


    def setup(self):
        '''Always run at the start of each test'''
        super(TestHbA1cHctOutOfRange, self).setup_class()
        super(TestHbA1cHctOutOfRange, self).setup()


    def teardown(self):
        """Clean up resources after each test method."""
        super(TestHbA1cHctOutOfRange, self).teardown_class(format_sd=False)

    def _verify_sample_type_and_error_code(self, error_code_expected, sample_type_expected):
        """Verify HCT range validation for capillary blood samples.

               This test verifies that the instrument correctly detects and handles cases where
               the measured HCT value is outside the expected range for capillary blood samples.

               Steps:
                   1. Setup HbA1c test with capillary blood sample type
                   2. Configure test to expect HCT failure
                   3. Verify error detection and handling
                   4. Validate error message and sample type

               Expected Results:
                   - System should detect HCT out of range condition
                   - Appropriate error message should be displayed
                   - Test should be aborted
                   - Error code should match expected sample type
               """

        tr_list = TestResultList().get_list_of_results()
        tr_list.sort(reverse=True)
        test_result_set = tr_list[0]

        tr_file = TestResultFile(test_result_set)

        error_code = tr_file.tst_error_code
        sample_type = tr_file.sample_type

        return (error_code == int(error_code_expected) and sample_type == sample_type_expected)


    def test_HbA1c_out_of_range_capillary(self):
        """Verify HCT range validation for venous blood samples.

               This test verifies that the instrument correctly detects and handles cases where
               the measured HCT value is outside the expected range for venous blood samples.

               Steps:
                   1. Setup HbA1c test with venous blood sample type
                   2. Configure test to expect HCT failure
                   3. Verify error detection and handling
                   4. Validate error message and sample type

               Expected Results:
                   - System should detect HCT out of range condition
                   - Appropriate error message should be displayed
                   - Test should be aborted
                   - Error code should match expected sample type
               """

        self.logging.info(
            '*** Test Start: HbA1c simulated system test - HCT out of range - Capillary.')

        self.HbA1c_setup_with_patient_details(sample='Capillary',
                                            ohct_filter=PLASMA_FILTER,
                                            expect_hct_fail=True)

        verdict = self.wait_for_serial_output(ERROR_OPTICAL_HB_INVALID_SAMPLE_APPLIED)

        self.catch_and_clear_sample_concentration_out_of_range_error()

        self.complete_to_end()

        assert verdict, 'FAIL: Invalid sample error not found'

        assert self._verify_sample_type_and_error_code(ERROR_OPTICAL_HB_INVALID_SAMPLE_APPLIED,
                                                       FINGER_STICK_BLOOD),'FAIL: Failed to verify Sample type and Error Code.'

        self.logging.info('*** Test Complete: HbA1c simulated system test - HCT out of range - Capillary.')


    def test_HbA1c_out_of_range_venous(self):
        """Verify HCT range validation for quality control samples.

               This test verifies that the instrument correctly detects and handles cases where
               the measured HCT value is outside the expected range for quality control samples.

               Steps:
                   1. Setup HbA1c test with QC sample type
                   2. Configure test to expect HCT failure
                   3. Verify error detection and handling
                   4. Validate error message and sample type

               Expected Results:
                   - System should detect HCT out of range condition
                   - Appropriate error message should be displayed
                   - Test should be aborted
                   - Error code should match expected sample type
               """

        self.logging.info(
            '*** Test Start: HbA1c simulated system test - HCT out of range - Venous.')

        self.HbA1c_setup_with_patient_details(sample='Venous',
                                            ohct_filter=PLASMA_FILTER,
                                            expect_hct_fail=True)

        verdict = self.wait_for_serial_output(ERROR_OPTICAL_HB_INVALID_SAMPLE_APPLIED)

        self.catch_and_clear_sample_concentration_out_of_range_error()

        self.complete_to_end()

        assert verdict, 'FAIL: Invalid sample error not found'

        assert self._verify_sample_type_and_error_code(ERROR_OPTICAL_HB_INVALID_SAMPLE_APPLIED,
                                                       VENOUS_BLOOD), 'FAIL: Failed to verify Sample type and Error Code.'

        self.logging.info('*** Test Complete: HbA1c simulated system test - HCT out of range - Venous.')


    def test_HbA1c_out_of_range_qc(self):
        """
        Simulated system test for HbA1c: HCT out-of-range for QC sample type.

        This test verifies that the instrument correctly detects an HCT out-of-range
        condition when a QC sample is selected, but the measured HCT (due to
        `ohct_filter=WHOLE_BLOOD_FILTER` in this context) is inconsistent with a
        liquid control solution profile. It asserts that the instrument aborts
        the test and displays an "Invalid Sample" error specifically for QC.

        Key validations include:
        - The instrument detects the HCT mismatch for QC sample.
        - The expected `ERROR_CODE_INVALID_SAMPLE` error is triggered.
        - The system's error state can be cleared.
        - The recorded error code and sample type in the audit log match expectations.

        Test Scenario:
            1. Set up the HbA1c QC test using Scheme 1.
            2. Configure the optical HCT filter to `WHOLE_BLOOD_FILTER` (which will cause a mismatch for liquid control).
            3. Configure to expect an HCT failure (`expect_hct_fail=True`).
            4. Wait for the `ERROR_CODE_INVALID_SAMPLE` serial output.
            5. Catch and clear the hematocrit out-of-range error.
            6. Complete the test sequence.
            7. Assert that the expected error message was found.
            8. Verify the recorded sample type (`LIQUID_CONTROL`) and error code in the audit log.

        Assertions:
            - The `ERROR_CODE_INVALID_SAMPLE` message is detected in the serial output.
            - The sample type recorded in the test result is `LIQUID_CONTROL`.
            - The error code recorded in the test result is `ERROR_CODE_INVALID_SAMPLE`.

        Raises:
            AssertionError: If the invalid sample error is not found, or if the recorded
                            sample type or error code do not match expected values.
        """

        self.logging.info(
            '*** Test Start: HbA1c simulated system test - HCT out of range - QC.')

        self.qc_setup_HbA1c_scheme2(ohct_filter=WHOLE_BLOOD_FILTER, expect_hct_fail=True)

        verdict = self.wait_for_serial_output(ERROR_CODE_INVALID_SAMPLE)

        self.catch_and_clear_hematocrit_out_of_range_error()

        self.complete_to_end()

        assert verdict, 'FAIL: Invalid sample error not found in serial output for QC HCT out of range.'

        assert self._verify_sample_type_and_error_code(ERROR_CODE_INVALID_SAMPLE,
                                                       LIQUID_CONTROL), 'FAIL: Failed to verify Sample type and Error Code for QC HCT out of range.'

        self.logging.info(
            '*** Test Complete: HbA1c simulated system test - HCT out of range - QC.')

