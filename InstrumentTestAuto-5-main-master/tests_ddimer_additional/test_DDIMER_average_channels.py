"""
Test for D-Dimer assay averaging (AOS command).

This test verifies the Averaged Optical Signal (AOS) command, which averages
channels 1, 2, and 3 in the script, and checks if the result matches the expected outcome.
"""


from __future__ import absolute_import
from framework.test.nottest import nottest


from framework.immuno.base_test_ddimer import BaseTestDDimer
from framework.assay_general.TR_List import TestResultList
from framework.assay_general.TR_File import TestResultFile
from framework.assay_general.constants import WHOLE_BLOOD_FILTER, NO_ERROR_CODE

NUMBER_OF_CHANNELS = 3


class TestDdimerAveraging(BaseTestDDimer):

        
    @nottest
    def get_information_from_test_result(self):
        """
         Extracts test result and error code from the test result file.

         This method specifically retrieves the averaged value from the AOS command
         and the associated error code from the audit log.

         Returns:
             tuple: A tuple containing the averaged result (float) and the error code (int).
         """
        
        tr_list = TestResultList().get_list_of_results()
        tr_list.sort(reverse=True)
        test_result_set = tr_list[0]

        tr_file = TestResultFile(test_result_set)
        
        error_code = tr_file.tst_error_code
        
        result_1 = tr_file.result_x_raw_signal_value(block_number=2)
        
        return result_1, error_code
        

    def test_DDIMER_final_result(self):
        """
        Validates the D-Dimer final result and AOS command averaging.

        This test executes the D-Dimer assay and verifies that the Averaged Optical
        Signal (AOS) result, derived from averaging channels 1, 2, and 3, matches
        the expected outcome. It also ensures no unexpected error codes are present.

        Raises:
            AssertionError: If the test fails to generate a result, if the
                            calculated AOS result doesn't match the instrument's
                            result, or if an unexpected error code is found.
        """
        self.logging.info(
            '*** Test Start: DDIMER simulated system test - Verifying the final D-Dimer result.')

        self.ddimer_setup_no_patient_details(sample='Capillary', ohct_filter=WHOLE_BLOOD_FILTER)
         
        verdict, optical_signal_list = self.run_ddimer_sequence_and_get_optical_values()

        self.complete_to_end()

        assert verdict, 'FAIL: DDIMER failed to generate result - Check if QOS is negative.'
        
        final_result_test = self.get_average_of_optical_signals(optical_signal_list, start=1)
        
        final_result_uut, error_code = self.get_information_from_test_result()
        
        is_final_result_valid = self.verify_final_test_result(final_result_test, final_result_uut)
        
        assert is_final_result_valid, 'FAIL: Final result from test does not match Final result from UUT.'
        
        assert error_code == NO_ERROR_CODE, 'FAIL: D-Dimer test result is not valid.'
        
        self.logging.info(
            '*** Test Complete: DDIMER simulated system test - Verifying the final D-Dimer result.')


