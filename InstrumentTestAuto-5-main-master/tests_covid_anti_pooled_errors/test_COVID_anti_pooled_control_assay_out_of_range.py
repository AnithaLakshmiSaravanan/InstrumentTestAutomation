"""
This test script verifies that the instrument can correctly detect an out-of-range Control Assay result for the Covid
Antigen Assay and handle the situation by throwing an error and aborting the test.
It uses a Lot of Calibration File with modified control threshold limits to simulate the out-of-range condition.

"""
from __future__ import absolute_import
from framework.immuno.base_test_covid_antigen_pooled import BaseTestCovidAntiPooled
from framework.assay_general.constants import SCRIPT_COMPLETE, PVREL_INDICATOR
from framework.immuno.immuno_constants import (ERROR_TEST_CONTROL_FAIL, SPSC_COMMAND_ACCEPTED,
                                               ERROR, QOS_OK_MESSAGE,
                                               THRESH_CHECK_OK_MESSAGE, ERROR_THRESH_CHECK_FAILED)

COVID_ANTI_POOLED_CTRL_ASSAY_LIMITS_MOD = "covid_binaries/covid_anti_pooled/Master_Covid_Anti_Pooled_1000243_ctrl_thresh_limits_mod.lct"


class TestCovidAntiPooledControlAssayOutOfRange(BaseTestCovidAntiPooled):

    def run_covid_antigen_sequence_and_catch_threshold_error(self):
        """
        This method runs the Covid pooled antigen sequence while monitoring for threshold errors.
        If an out-of-range condition is encountered, it will return the corresponding result.
        """
        self.wait_for_serial_output(SPSC_COMMAND_ACCEPTED,
                                    timeout=240,
                                    error_condition=ERROR)

        self.wait_for_serial_output(THRESH_CHECK_OK_MESSAGE,
                                    test_step=False,
                                    timeout=60,
                                    error_condition=ERROR_THRESH_CHECK_FAILED)

        self._simulate_fluid_mov_in_all_channels_to_target_b()

        self.wait_for_serial_output('RSP:{TYPE:HTR',
                                    test_step=False,
                                    timeout=320)

        self.wait_for_serial_output(PVREL_INDICATOR,
                                    timeout=120,
                                    error_condition=ERROR)

        self._simulate_fluid_return_for_all_channels()

        # Turn on LEDs for wet spatial spectrometer scan.
        self.wait_for_serial_output(SPSC_COMMAND_ACCEPTED,
                                    timeout=120,
                                    error_condition=ERROR)

        self._turn_on_covid_sample_leds()

        self.wait_for_serial_output(QOS_OK_MESSAGE,
                                    test_step=False,
                                    timeout=60)

        self.wait_for_serial_output(SCRIPT_COMPLETE,
                                    timeout=90,
                                    error_condition=ERROR)

        result = self.wait_for_serial_output(ERROR_TEST_CONTROL_FAIL,
                                             test_step=False,
                                             timeout=10)

        return result

    def test_Covid_Anti_pooled_control_assay_out_of_range(self):
        """
        This test simulates a Covid Pooled Antigen assay and verifies that
        the instrument aborts the test and raises an error when the result from the
        Control Assay is outside the limits specified in the Lot Calibration File.

        """
        # Copy the appropriate Lot file from those available.
        assert self.overwrite_and_program_new_lot_file(
            lct_file_path=COVID_ANTI_POOLED_CTRL_ASSAY_LIMITS_MOD), 'Error programming new tag.'

        self.logging.info(
            '*** Test Start: Covid antigen pooled simulated system test - Control Assay out of range.')

        self.covid_pooled_antigen_setup_no_patient_details(num_of_patients_to_add=2)

        verdict = self.run_covid_antigen_sequence_and_catch_threshold_error()

        self.clear_error_and_complete_to_end()

        assert verdict, 'COVID antigen pooled test failed to generate result - Check if QOS is negative.'

        self.logging.info(
            '*** Test Complete: Covid antigen pooled simulated system test - Control Assay out of range.')
