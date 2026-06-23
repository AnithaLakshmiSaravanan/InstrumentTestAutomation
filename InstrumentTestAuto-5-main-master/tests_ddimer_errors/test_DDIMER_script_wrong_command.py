"""
Test for D-Dimer assay script command recognition.

This test verifies that the instrument reports an error to the user
and aborts the test if a command is not recognized by the script parser.
"""

from __future__ import absolute_import
from framework.assay_general.constants import (PLASMA_FILTER, ANIM_MIN_WAIT,
                                               ERROR_CMD_NOT_FOUND, SPH_COMMAND_ACCEPTED)
from framework.immuno.base_test_ddimer import BaseTestDDimer
from framework.immuno.immuno_constants import ERROR

DDIMER_WRONG_COMMAND = 'ddimer_binaries/assay_processing_lcfs/Master_DDimer_1000243_wrong_command.lct'


class TestDDimerScriptWrongCommand(BaseTestDDimer):

        
    def test_DDimer_script_wrong_command(self):
        """
               Validates instrument behavior when a script command is unrecognized (SRS-4507).

               This test verifies that if a command in the lot file script isn't
               a recognized API command, the software reports an error and
               terminates the test.

               Raises:
                   AssertionError: If programming the lot file fails, if the expected
                                   error isn't detected, or if the test result isn't
                                   marked as invalid.
               """
        assert self.overwrite_and_program_new_lot_file(lct_file_path=
                                                       DDIMER_WRONG_COMMAND), 'FAIL:Error programming new tag.'
        
        self.logging.info(
            '*** Test Start: D-Dimer simulated system test - Test aborted due if command is not recognised.')
        
        self.ddimer_setup_with_patient_details_no_fluid_move()
        
        self._perform_wet_ohct_measurements(ohct_filter=PLASMA_FILTER)
        
        self.wait_for_serial_output(SPH_COMMAND_ACCEPTED,
                                    timeout=30,
                                    error_condition=ERROR)
        
        verdict = self.wait_for_serial_output(ERROR_CMD_NOT_FOUND,
                                              timeout=10)

        self.sleep(ANIM_MIN_WAIT)
        
        self.clear_error_and_complete_to_end()

        assert verdict, 'FAIL: Error not detected.'

        assert self.is_last_test_invalid(), "FAIL: Expected invalid test result"
        
        self.logging.info('*** Test Complete: D-Dimer simulated system tests - Abort test if command is not recognised.')

