"""
Test for D-Dimer assay script command parameter validation.

This test verifies that the instrument reports an error and aborts the test
if any command within the assay script is provided with an insufficient number of parameters.
"""

from __future__ import absolute_import
from framework.assay_general.constants import PLASMA_FILTER, ANIM_MIN_WAIT, SPH_COMMAND_ACCEPTED
from framework.immuno.base_test_ddimer import BaseTestDDimer
from framework.immuno.immuno_constants import ERROR, ERROR_BAD_ARGS

DDIMER_MISSING_PARAMS = 'ddimer_binaries/assay_processing_lcfs/Master_DDimer_1000243_missing_params.lct'


class TestDDimerScriptMissingParams(BaseTestDDimer):

        
    def test_DDimer_script_missing_params_in_command(self):
        """
               Validates instrument behavior when a script command has missing parameters (SRS-4508).

               This test verifies that if a command in the lot file script contains
               an insufficient number of parameters, the software reports an error
               and terminates the test.

               Raises:
                   AssertionError: If programming the lot file fails, if the expected
                                   error isn't detected, or if the test result isn't
                                   marked as invalid.
               """
        assert self.overwrite_and_program_new_lot_file(lct_file_path=
                                                       DDIMER_MISSING_PARAMS),'FAIL: Error programming new tag.'

        self.logging.info(
            '*** Test Start: D-Dimer simulated system test - Test aborted due to a command having missing parameters.')
        
        self.ddimer_setup_with_patient_details_no_fluid_move()
        
        self._perform_wet_ohct_measurements(ohct_filter=PLASMA_FILTER)
        
        self.wait_for_serial_output(SPH_COMMAND_ACCEPTED,
                                    timeout=30,
                                    error_condition=ERROR)
        
        verdict = self.wait_for_serial_output(ERROR_BAD_ARGS,
                                              timeout=10)

        self.sleep(ANIM_MIN_WAIT)
        
        self.clear_error_and_complete_to_end()

        assert verdict, 'FAIL: Error not detected.'

        assert self.is_last_test_invalid(), "FAIL: Expected invalid test result"
        
        self.logging.info(
            '*** Test Complete: D-Dimer simulated system tests - Test aborted due to a command having missing parameters.')


