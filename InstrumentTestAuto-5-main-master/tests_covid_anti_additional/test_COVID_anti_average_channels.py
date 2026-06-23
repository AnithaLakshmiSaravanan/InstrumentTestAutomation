"""
This test file is designed to verify the correct execution of the AOS command in the Covid Antigen Assay.

The key goal is
to ensure that the instrument correctly averages the optical signals from specific channels
and verifies the results based on the calibration file version in use.

The AOS command computes the average signal from certain optical channels.
This varies between the CE and JAPAN calibration files:
    - CE lot calibration files average signals from channels 1, 2, and 3.
    - JAPAN lot calibration files average signals from channels 2 and 3.
"""

from __future__ import absolute_import
from framework.assay_general.TR_List import TestResultList
from framework.assay_general.constants import NO_ERROR_CODE
from framework.immuno.base_test_covid_antigen import BaseTestCovidAnti


COVID_ANTI_JAPAN = 'covid_binaries/covid_anti/Master_Covid_Anti_1000243_JAPAN.lct'


class TestCovidAntiAveraging(BaseTestCovidAnti):

    def setup(self):
        """Prepare the environment and ensure the test setup is ready."""
        self.setup_class()
        super(TestCovidAntiAveraging, self).setup()

    def teardown(self):
        """Clean up and delete any programmed lot files from the instrument."""
        self.teardown_class()

    def verify_Covid_Anti_AOS_command(self, start_channel):
        """
        Verifies the AOS command during the Covid Antigen process to ensure that
        the optical signals are correctly averaged based on the calibration file in use.

        This test steps through the antigen process.

        Test Flow:
            1. The unit under test is prepared to run Covid Antigen assay.
            2. A nasal sample is applied.
            3. The device door is closed.
            4. Fluid detection triggers are simulated.
            5. A suitable illumination profile is applied.
            6. AOS computes the average of the relevant channels based on the calibration file.
            7. The computed average is then compared with the value from the UUT.

        This test verifies the AOS command but does not validate the final assay result.

        Args:
            start_channel (int): The starting channel for averaging (channel 1 for CE, channel 2 for JAPAN).
        """

        self.covid_antigen_setup_no_patient_details(sample='Nasal')

        verdict, optical_signal_list = self.run_covid_antigen_sequence_and_get_optical_values()

        self.complete_to_end()

        assert verdict, 'COVID failed to generate result - Check if QOS is negative.'

        AOS_result_test = self.get_average_of_optical_signals(optical_signal_list, start_channel)

        tr_file = TestResultList().get_last_result()

        error_code = tr_file.tst_error_code

        AOS_result_uut = tr_file.result_x_raw_signal_value(block_number=4)

        is_AOS_result_valid = self.verify_final_test_result(AOS_result_test, AOS_result_uut)

        assert is_AOS_result_valid, 'ERROR: Calculated average result from framework does not match AOS result from UUT'

        assert error_code == NO_ERROR_CODE, 'ERROR: COVID Antigen test result contains errors.'

    def test_Covid_Anti_AOS_command_CE(self):
        """
        Covid antigen system test for CE lot calibration file.
        This test verifies the AOS command on channels 1, 2, and 3 in CE calibration file.
        """

        self.logging.info(
            '*** Test Start: Verifying AOS command on channels 1, 2, and 3 for CE lot calibration file.')

        self.verify_Covid_Anti_AOS_command(start_channel=1)

        self.logging.info(
            '*** Test Complete:  Verifying AOS command on channels 1, 2, and 3 for CE lot calibration file.')

    def test_Covid_Anti_AOS_command_Japan(self):
        """
        Covid antigen system test for Japan lot calibration file.
        This test verifies the AOS command on channels 2 and 3 in Japan calibration file.
        """
        assert self.overwrite_and_program_new_lot_file(lct_file_path=COVID_ANTI_JAPAN), ('Error programming new '
                                                                                               'tag.')

        self.logging.info(
            '*** Test Start: Verifying AOS command on channels 2 and 3 for Japan lot calibration file.')

        self.verify_Covid_Anti_AOS_command(start_channel=2)

        self.logging.info(
            '*** Test Complete: Verifying AOS command on channels 2 and 3 for Japan lot calibration file.')
