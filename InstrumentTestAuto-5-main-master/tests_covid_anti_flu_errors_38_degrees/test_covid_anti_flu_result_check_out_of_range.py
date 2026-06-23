"""
This test checks if the Covid Ag & Flu A/B assays correctly identifies and handles scenarios where the measured
signals from the assay are outside the defined limits.
It specifically uses the RESULT_CHECK command's limits to
ensure the instrument can appropriately abort and report an error.

"""
from framework.assay_general.constants import ANIM_MIN_WAIT
from framework.immuno.base_test_covid_antigen_flu import BaseTestCovidAntiFlu
from framework.immuno.immuno_constants import (SPSC_COMMAND_ACCEPTED, ERROR, QOS_COMMAND, ERROR_THRESH_CHECK_FAILED,
                                               THRESH_CHECK_OK_MESSAGE, LED_AS_COVID_WHITE_VALUE_0,
                                               LED_AS_COVID_WHITE_VALUE_1, LED_AS_COVID_WHITE_VALUE_2,
                                               LED_AS_COVID_WHITE_VALUE_3)

COVID_ANTI_FLU_38_RESULT_CHECK_LIMITS = 'covid_flu_binaries/covid_flu_38_binaries/Master_Covid_Anti_Flu_38_1000243_result_check_limits.lct'


class TestCovidAntiFlu38ResultOutOfThresholdRange(BaseTestCovidAntiFlu):

    def run_covid_antigen_flu_sequence_signal_out_of_threshold_range(self):
        self.wait_for_serial_output(SPSC_COMMAND_ACCEPTED,
                                    timeout=240,
                                    error_condition=ERROR,
                                    test_step=True)

        self.wait_for_serial_output(THRESH_CHECK_OK_MESSAGE,
                                    test_step=True,
                                    timeout=60)

        self._simulate_fluid_mov_in_channels_to_target_a(wait_for_fmix=True)

        self.wait_for_serial_output(SPSC_COMMAND_ACCEPTED,
                                    timeout=120,
                                    error_condition=ERROR,
                                    test_step=True)

        self._turn_on_sample_leds(value_0=LED_AS_COVID_WHITE_VALUE_0,
                                  value_1=LED_AS_COVID_WHITE_VALUE_1,
                                  value_2=LED_AS_COVID_WHITE_VALUE_2,
                                  value_3=LED_AS_COVID_WHITE_VALUE_3)

        self.wait_for_serial_output(QOS_COMMAND,
                                    test_step=True,
                                    timeout=60)

        result = self.wait_for_serial_output(ERROR_THRESH_CHECK_FAILED,
                                             test_step=False,
                                             timeout=30)

        return result

    def test_covid_antigen_flu_result_out_of_threshold_range(self):
        """
        Executes a simulated test to verify that the Covid Ag & Flu A/B assays appropriately
         handles signals that are outside the defined result range.

         This test involves copying the modified lot file containing result limits and
         executing the Covid Ag & Flu A/B test sequence.
         If the measured signals exceed the limits,
         the test should abort and indicate an error.

         The process can be summarised as follows:
             1. Ensure the lot file is correctly programmed.
             2. Initialize the testing environment without patient details.
             3. Run the covid Ag & Flu A/B sequence and check for error signals.
             4. Validate that an error was detected and the test is marked invalid.
         """

        assert self.overwrite_and_program_new_lot_file(
            lct_file_path=COVID_ANTI_FLU_38_RESULT_CHECK_LIMITS), 'Error programming new tag.'

        self.logging.info(
            '*** Test Start: Covid Ag/Flu simulated smoke test')

        self.covid_antigen_flu_setup_no_patient_details(sample='Nasal')

        verdict = self.run_covid_antigen_flu_sequence_signal_out_of_threshold_range()

        self.sleep(ANIM_MIN_WAIT)

        self.clear_error_and_complete_to_end()

        assert verdict, 'ERROR: Error not detected or timeout is incorrect'

        assert self.is_last_test_invalid(), "Expected invalid test result"

        self.logging.info(
            '*** Test Complete: Covid Ag/Flu simulated smoke tests')
