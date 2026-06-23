'''
Created on 23rd of March 2020
Updated on 23 December 2020

This test verifies SRS 4514.
At the end of each test, the software shall re-initialise
the spectrometer measurement parameters to a default state.

POCBUG-1157

@author: tp
@Author: VB

'''

from __future__ import absolute_import
from framework.application import application
from framework.assay_general.constants import WHOLE_BLOOD_FILTER
from framework.inr.base_test_inr import BaseTestInr
from framework.inr.inr_constants import (DIGIPOT_VALUES, LOWER_INR_TIMES)

SCAN_TYPE_TEMPORAL = 1


class TestResetSpectroMeasParams(BaseTestInr):

    def get_spectro_meas_params(self):

        cmd = application.get_spectro_meas_params(SCAN_TYPE_TEMPORAL)

        wait_string = "RSP:{TYPE:SPECTRO_MEAS_PARAMS_PRINT"
        output = self.wait_for_serial_output(
            wait_string,
            wrapped_command=cmd,
            test_step=False,
            timeout=25
        )

        return output

    def return_spectro_meas_params(self, output):
        spectro_meas_params = []

        output_lines = output.replace("\r", "").split("\n")

        for line in output_lines:
            if "beginPosition" in line:
                value = line.split("=")[1].strip()
                value = int(value)
                spectro_meas_params.append(value)
            elif "numberOfSpectraPerPosition" in line:
                value = line.split("=")[1].strip()
                value = int(value)
                spectro_meas_params.append(value)

        return spectro_meas_params

    def test_INR_reset_spectro_meas_params(self):
        '''INR Simulated Smoke Test, Verifying re-initialisation of spectro
        measurements parameters to default state.
        This test steps through the INR process to the point of getting a
        result on screen and verifies that the spectro measurements analysis parameters
        will be re-initialised before to default values at the end of a test.

        The Test requires an instrumented device and strip.

        The strip detect sample detect and fluid detect points are controlled
        via the Pi breakout, the Strip used has a scanned image of the strip
        for edge detect and a barcode for the read.

        The UI is driven via the console touch command.

        This test could be read as::

            Given the UUT is ready to measure INR 
            When a sample is applied
            When the door is closed 
            When the fluid detects are triggered 
            When a suitable illumination profile is given
            Then a correct INR result is displayed
            and the spectro measurements parameters
            are re-initialised before starting a new test.

        .. note:: This test does not validate the actual result it merely
                  registers that a result was returned.

        '''

        self.logging.info(
            '*** Test Start: Verifying SRS-4514 - Spectro meas parameters re-initialised.')

        spectro_meas_params_output = self.get_spectro_meas_params()

        spectro_meas_params_before = self.return_spectro_meas_params(spectro_meas_params_output)

        self.logging.info("__ spectro_meas_params_before: {} __"
                          .format(spectro_meas_params_before))

        self.inr_setup_no_patient()

        verdict = self.run_inr_sequence_with_ohct(
            DIGIPOT_VALUES, LOWER_INR_TIMES, WHOLE_BLOOD_FILTER)

        self.complete_to_end()

        assert verdict, 'INR failed to generate result'

        spectro_meas_params_output = self.get_spectro_meas_params()

        spectro_meas_params_after = self.return_spectro_meas_params(spectro_meas_params_output)

        self.logging.info("__ spectro_meas_params_after: {} __"
                          .format(spectro_meas_params_after))

        spectro_meas_params_set_to_default = (spectro_meas_params_before == spectro_meas_params_after)

        assert spectro_meas_params_set_to_default, 'ERROR: Spectro meas parameters are different from before and ' \
                                                   'after the test. '

        self.logging.info(
            '*** Test Complete: Verifying SRS-4514 - Spectro meas parameters re-initialised.')
