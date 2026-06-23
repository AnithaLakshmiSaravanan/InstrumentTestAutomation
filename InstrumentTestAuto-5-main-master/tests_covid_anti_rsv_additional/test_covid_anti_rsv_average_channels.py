"""
Test for Covid Antigen/RSV Assay.

Verifies the AOS command used to average channels 2 and 3 in the script
and checks if the result matches the expected outcome.
"""

from __future__ import absolute_import
from framework.assay_general.TR_List import TestResultList
from framework.assay_general.constants import NO_ERROR_CODE
from framework.immuno.base_test_covid_antigen_rsv import BaseTestCovidAntiRSV

NUMBER_OF_CHANNELS = 2


class TestCovidAntiRSVAveraging(BaseTestCovidAntiRSV):

    @staticmethod
    def get_AOS_result_and_error_code_from_tst_results():
        """
        Extracts the test result and error code from the test result file,
        specifically checking the averaged value of the AOS command.
        """

        tr_file = TestResultList().get_last_result()

        error_code = tr_file.tst_error_code

        result_1 = tr_file.result_x_raw_signal_value(block_number=4)

        return result_1, error_code

    def test_Covid_Anti_RSV_AOS_command(self):
        """
        Executes the Covid antigen/RSV test and validates the AOS command, which averages the signals
        from channels 1,2 and 3, then compares it to the expected result.

        Steps:
        - Set up the test with nasal samples.
        - Run the antigen sequence to capture optical signals.
        - Verify that the AOS result matches the expected average.
        - Ensure the error code (no error code) is valid and the result is accurate.

        Raises:
            AssertionError: If the test fails to generate a result, or if the calculated AOS result
            doesn't match the UUT result, or if the error code is not valid.
        """

        self.logging.info(
            '*** Test Start: Covid antigen/RSV  simulated system test - Verifying AOS command on channels 1, '
            '2 and 3.')

        self.covid_antigen_rsv_setup_no_patient_details(sample='Nasal')

        verdict, optical_signal_list = self.run_covid_antigen_rsv_sequence_and_get_optical_values()

        self.complete_to_end()

        assert verdict, 'COVID antigen/RSV test failed to generate result - Check if QOS is negative.'

        AOS_result_test = self.get_average_of_optical_signals(optical_signal_list, start=2)

        AOS_result_uut, error_code = self.get_AOS_result_and_error_code_from_tst_results()

        is_AOS_result_valid = self.verify_final_test_result(AOS_result_test, AOS_result_uut)

        assert is_AOS_result_valid, ('ERROR: Calculated average result from framework does not match AOS result from '
                                     'UUT.')

        assert error_code == NO_ERROR_CODE, 'ERROR: Covid Antigen/RSV test result is not valid.'

        self.logging.info(
            '*** Test Complete:  Covid antigen/RSV simulated system test - Verifying AOS command on channels 1, '
            '2 and 3.')
