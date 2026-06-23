'''
Created on 09 Dec 2020

Test for Covid Sero Assay.

Testing AOS command (AOS 6 0 0) used to average channels 1 and 2 in script
(channels 2 and 3 in lot file) and verifying the result.

@author: VB

'''

from __future__ import absolute_import
from framework.assay_general.TR_File import TestResultFile
from framework.assay_general.TR_List import TestResultList
from framework.assay_general.constants import NO_ERROR_CODE
from framework.immuno.base_test_covid_sero import BaseTestCovidSero

NUMBER_OF_CHANNELS = 2


class TestCovidSeroAveraging(BaseTestCovidSero):



    def get_average_of_two_optical_signals(self, optical_signals):
        """ Extract corrected optical signals from all channels
            and calculate the average from channels 2 and 3.
        """
        optical_signals_list = []

        self.logging.info("optical_signals {}".format(optical_signals))

        optical_signal_params_2 = optical_signals[0]
        optical_signals_list.append(optical_signal_params_2["corrected_signal"])

        optical_signal_params_3 = optical_signals[1]
        optical_signals_list.append(optical_signal_params_3["corrected_signal"])

        self.logging.info("optical signals used for averaging : {}".format(optical_signals_list))
        average_of_signals = sum(optical_signals_list) / NUMBER_OF_CHANNELS

        return average_of_signals


    def get_AOS_result_and_error_code_from_tst_results(self):
        """ Extract test result from result blocks 3 and 4 in lot file(2 and 3 in test
            results) and calculate the average which is the result from AOS command on channels 1 and 2 in script.
        """

        tr_list = TestResultList().get_list_of_results()
        tr_list.sort(reverse=True)
        test_result_set = tr_list[0]

        tr_file = TestResultFile(test_result_set)

        error_code = tr_file.tst_error_code

        result_assay_2 = tr_file.result_x_raw_signal_value(block_number=2)
        result_assay_3 = tr_file.result_x_raw_signal_value(block_number=3)

        result_1 = (result_assay_2+result_assay_3)/NUMBER_OF_CHANNELS

        self.logging.info("average of raw_signal from block 3 and block 4 {}".format(result_1))

        return result_1, error_code


    def test_Covid_AOS_command(self):
        """Covid serology simulated system test.

        This test steps through the antigen process to the point of
        getting a result on screen.

        The Test requires an instrumented device and strip.

        The strip detect sample detect and fluid detect points are controlled
        via the Pi breakout, the Strip used has a scanned image of the strip
        for edge detect and a barcode for the read.

        The UI is driven via the console touch command.

        This test could be read as::

            Given the UUT is ready to measure antigen
            When a sample is applied
            When the door is closed
            When the fluid detects are triggered
            When a suitable illumination profile is given
            Then optical signals are stored in each channel
            and AOS (the average) of channels 2 and 3
            is taken and stored as Assay 6 waveband 1.

        .. note:: This test does not validate the actual result it merely
                  registers that a result was returned.


        """

        self.logging.info(
            '*** Test Start: Covid antigen simulated system test - Verifying AOS command on channels 2 and 3.')

        self.covid_sero_setup_no_patient_details()

        verdict, optical_signal_list, _ = self.run_covid_sequence_and_get_optical_values()

        assert verdict, 'COVID failed to generate result - Check if QOS is negative.'

        self.complete_to_end()

        AOS_result_test = self.get_average_of_two_optical_signals(optical_signal_list)

        AOS_result_uut, error_code = self.get_AOS_result_and_error_code_from_tst_results()

        is_AOS_result_valid = self.verify_final_test_result(AOS_result_test, AOS_result_uut)

        assert is_AOS_result_valid, 'ERROR: AOS result from test does not match AOS result from UUT.'

        assert error_code == NO_ERROR_CODE, 'ERROR: Covid Antigen test result is not valid.'

        self.logging.info(
            '*** Test Complete:  Covid antigen simulated system test - Verifying AOS command on channels 2 and 3.')

