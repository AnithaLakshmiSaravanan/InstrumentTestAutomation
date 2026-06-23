"""
Test for D-Dimer assay control assay out of range.

This test verifies that the instrument aborts the test and displays an error
when the control assay result is outside the specified limits in the Lot Calibration File.

Reference: S-RD-DOUT-00141 D-dimer Assay Proc Spec.
"""

from __future__ import absolute_import
from framework.immuno.base_test_ddimer import BaseTestDDimer
from framework.assay_general.constants import WHOLE_BLOOD_FILTER, SCRIPT_COMPLETE
from framework.immuno.immuno_constants import (ERROR_TEST_CONTROL_FAIL, SPSC_COMMAND_ACCEPTED,
                                               QOS_COMMAND, ERROR)

DDIMER_CTRL_ASSAY_LIMITS_MOD = "ddimer_binaries/assay_processing_lcfs/Master_DDimer_1000243_ctrl_thresh_limits_mod.lct"



class TestDdimerControlAssayOutOfRange(BaseTestDDimer):

    
    def run_ddimer_sequence_and_catch_threshold_error(self):
        """
         Validate behavior when a control threshold error is detected.

         This test simulates the D-Dimer process, ensuring the instrument
         detects and handles a control threshold error during the assay sequence.

         Returns:
             bool: True if the control test failure error is detected, False otherwise.
         """

        self.wait_for_serial_output(SPSC_COMMAND_ACCEPTED,
                                    timeout=240,
                                    error_condition=ERROR)
        
        self.wait_for_serial_output(QOS_COMMAND,
                                    test_step=False,
                                    timeout=60)
        
        self._simulate_fluid_mov_in_channels_to_target_C()

        # Turn on LEDs for wet spatial spectrometer scan.
        self.wait_for_serial_output(SPSC_COMMAND_ACCEPTED,
                                    timeout=240,
                                    error_condition=ERROR)

        self._turn_on_sample_leds()

        self.wait_for_serial_output(QOS_COMMAND,
                                    test_step=False,
                                    timeout=60)

        self.wait_for_serial_output(SCRIPT_COMPLETE,
                                    timeout=90,
                                    error_condition=ERROR)
        
        result = self.wait_for_serial_output(ERROR_TEST_CONTROL_FAIL,
                                             test_step=False,
                                             timeout=10)
        
        return result
    

    def test_DDIMER_control_assay_out_of_range(self):
        """
        Validate behavior when control assay result is out of range.

        This test simulates the D-Dimer process, ensuring the instrument
        throws an error and aborts the test if the control assay result
        is not within the specified limits.

        Raises:
            AssertionError: If the error is not detected or the test is not aborted.
        """
        assert self.overwrite_and_program_new_lot_file(lct_file_path=
                                                       DDIMER_CTRL_ASSAY_LIMITS_MOD), 'FAIL: Error programming new tag.'
        
        self.logging.info('*** Test Start: DDIMER simulated system test - Verifying DDAP 123.')

        self.ddimer_setup_no_patient_details(sample='Capillary', ohct_filter=WHOLE_BLOOD_FILTER)
        
        verdict = self.run_ddimer_sequence_and_catch_threshold_error()

        self.clear_error_and_complete_to_end()

        assert verdict, 'FAIL: DDIMER failed to generate result - Check if QOS is negative.'

        self.logging.info(
            '*** Test Complete: DDIMER simulated system test - Verifying DDAP 123.')



