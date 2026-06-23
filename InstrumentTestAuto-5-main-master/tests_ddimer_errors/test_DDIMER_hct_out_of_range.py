"""
Test for DDIMER assay hematocrit (HCT) out of range.

This test verifies that the instrument aborts the test and displays an error
when the calibrated HCT measured does not match the sample selected by the user.

Ref: S-RD-DOUT-00141 D-dimer Assay Proc Spec.

"""

from __future__ import absolute_import
from framework.assay_general.constants import (WHOLE_BLOOD_FILTER, PLASMA_FILTER, FINGER_STICK_BLOOD,
                                               VENOUS_BLOOD, PLASMA, ERROR_CODE_INVALID_SAMPLE, LIQUID_CONTROL)
from framework.immuno.base_test_ddimer import BaseTestDDimer


class TestDDimerHctOutOfRange(BaseTestDDimer):

    @classmethod
    def setup_class(cls):
        pass # Performed as part of "test setup"

    @classmethod
    def teardown_class(cls, format_sd=True):
        pass # Performed as part of "test teardown"

    def setup(self):
        '''Always run at the start of each test'''
        super(TestDDimerHctOutOfRange, self).setup_class()
        super(TestDDimerHctOutOfRange, self).setup()

    def teardown(self):
        '''Always run at the end of each test'''
        super(TestDDimerHctOutOfRange, self).teardown_class(format_sd=False)


    def test_DDimer_out_of_range_capillary(self):
        """
               Validate behavior when HCT is out of range for capillary samples.

               This test simulates the D-DIMER process, ensuring the instrument throws
               an error and aborts the test if the calibrated HCT does not match the
               selected capillary sample.

               Raises:
                   AssertionError: If the error is not detected or the test is not aborted.
               """
        
        self.logging.info(
            '*** Test Start: DDIMER simulated system test - HCT out of range - Capillary.')

        self.ddimer_setup_no_patient_details(sample='Capillary',
                                             ohct_filter=PLASMA_FILTER,
                                             expect_hct_fail=True)
        
        verdict = self.wait_for_serial_output(ERROR_CODE_INVALID_SAMPLE)

        self.catch_and_clear_hematocrit_out_of_range_error()
        
        self.complete_to_end()

        assert verdict, 'FAIL: Invalid sample error not found'

        assert self._verify_sample_type_and_error_code(ERROR_CODE_INVALID_SAMPLE,
                                                       FINGER_STICK_BLOOD),'FAIL: Failed to verify Sample type and Error Code.'

        self.logging.info('*** Test Complete: D-Dimer simulated system tests - hct out of range - Capillary.')
        
        
    def test_DDimer_out_of_range_venous(self):
        """
                Validate behavior when HCT is out of range for venous samples.

                This test simulates the DDIMER process, ensuring the instrument throws
                an error and aborts the test if the calibrated HCT does not match the
                selected venous sample.

                Raises:
                    AssertionError: If the error is not detected or the test is not aborted.
                """

        self.logging.info(
            '*** Test Start: DDIMER simulated system test - HCT out of range - Venous.')

        self.ddimer_setup_no_patient_details(sample='Venous', ohct_filter=PLASMA_FILTER, expect_hct_fail=True)
        
        verdict = self.wait_for_serial_output(ERROR_CODE_INVALID_SAMPLE)

        self.catch_and_clear_hematocrit_out_of_range_error()
        
        self.complete_to_end()

        assert verdict, 'FAIL: Invalid sample error not found'

        assert self._verify_sample_type_and_error_code(ERROR_CODE_INVALID_SAMPLE,
                                                       VENOUS_BLOOD), 'FAIL: Failed to verify Sample type and Error Code.'
        
        self.logging.info('*** Test Complete: D-Dimer simulated system tests - HCT out of range - Venous.')
        

    def test_DDimer_out_of_range_plasma(self):
        """
               Validate behavior when HCT is out of range for plasma samples.

               This test simulates the DDIMER process, ensuring the instrument throws
               an error and aborts the test if the calibrated HCT does not match the
               selected plasma sample.

               Raises:
                   AssertionError: If the error is not detected or the test is not aborted.
               """
         
        self.logging.info(
            '*** Test Start: DDIMER simulated system test - HCT out of range - Plasma.')
 
        self.ddimer_setup_no_patient_details(sample='Plasma', ohct_filter=WHOLE_BLOOD_FILTER, expect_hct_fail=True)
         
        verdict = self.wait_for_serial_output(ERROR_CODE_INVALID_SAMPLE)
        
        self.catch_and_clear_hematocrit_out_of_range_error()

        self.complete_to_end()

        assert verdict, 'FAIL: Invalid sample error not found'

        assert self._verify_sample_type_and_error_code(ERROR_CODE_INVALID_SAMPLE,
                                                       PLASMA), 'FAIL: Failed to verify Sample type and Error Code.'
         
        self.logging.info(
            '*** Test Complete: DDIMER simulated system test - HCT out of range - Plasma.')
        

    def test_DDimer_out_of_range_qc(self):
        """
               Validate behavior when HCT is out of range for quality control samples.

               This test simulates the DDIMER process, ensuring the instrument throws
               an error and aborts the test if the calibrated HCT does not match the
               selected quality control sample.

               Raises:
                   AssertionError: If the error is not detected or the test is not aborted.
               """
         
        self.logging.info(
            '*** Test Start: DDIMER simulated system test - HCT out of range - QC.')
 
        self.qc_setup_ddimer_scheme2(ohct_filter=WHOLE_BLOOD_FILTER,expect_hct_fail=True)
         
        verdict = self.wait_for_serial_output(ERROR_CODE_INVALID_SAMPLE)

        self.catch_and_clear_hematocrit_out_of_range_error()
        
        self.complete_to_end()

        assert verdict, 'FAIL: Invalid sample error not found'

        assert self._verify_sample_type_and_error_code(ERROR_CODE_INVALID_SAMPLE,
                                                       LIQUID_CONTROL), 'FAIL: Failed to verify Sample type and Error Code.'

        self.logging.info(
            '*** Test Complete: DDIMER simulated system test - HCT out of range - QC.')


