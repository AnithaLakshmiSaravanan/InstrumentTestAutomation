"""Test for CRP assay - Sensitivity Average Error.

This test verifies that the instrument correctly handles cases where the sensitivity
average calculation results in an error condition. It ensures proper error detection
and handling behavior.

Key Features:
- Validates sensitivity average error handling
- Verifies maximum difference error detection
- Ensures proper error code generation
- Tests result invalidation behavior
"""

from __future__ import absolute_import

from framework.assay_general.constants import WHOLE_BLOOD_FILTER, FINGER_STICK_BLOOD, ERROR_CODE_MAX_DIFF_EXCEEDED
from framework.immuno.base_test_crp import BaseTestCRP

CRP_SENSE_AVE_ERROR_FILE_1 = "crp_binaries/assay_processing_lcfs/Master_CRP_1000243_sensitivity_average_error.lct"


class TestCRPSenseAve_error(BaseTestCRP):


    def test_CRP_sense_ave_error(self):
        """Verify CRP assay behavior with sensitivity average error.

        This test verifies that the instrument correctly handles cases where
        the sensitivity average calculation results in an error condition.

        Steps:
            1. Program new lot file with sensitivity average error configuration
            2. Setup CRP test with patient details
            3. Run test sequence with error condition
            4. Verify error detection and handling
            5. Validate error code and sample type

        Expected Results:
            - System should detect sensitivity average error
            - Maximum difference error should be generated
            - Test should be marked as invalid
            - Error code should match expected value
            - Sample type should be correctly identified
        """
        assert self.overwrite_and_program_new_lot_file(lct_file_path=CRP_SENSE_AVE_ERROR_FILE_1), 'Error programming new tag.'

        self.logging.info('*** Test Start: CRP simulated system test - Sense average error.')

        self.crp_setup_with_patient_details(sample='Capillary', ohct_filter=WHOLE_BLOOD_FILTER)

        verdict = self.run_crp_sequence(result_invalid=True)

        maximum_diff_error = self.catch_thresh_maximum_difference_exceeded_error(verdict)

        self.complete_to_end()

        assert verdict, 'FAIL: CRP failed to generate a result - Check if QOS is negative.'

        assert maximum_diff_error, 'FAIL: Failed to generate Maximum difference exceeded error.'

        self._verify_sample_type_and_error_code(error_code_expected=ERROR_CODE_MAX_DIFF_EXCEEDED,
                                                sample_type_expected=FINGER_STICK_BLOOD)

        self.logging.info('*** Test Complete: CRP simulated system test - Sense average error.')
