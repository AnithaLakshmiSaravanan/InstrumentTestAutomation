from __future__ import absolute_import
from framework.assay_general.constants import NO_ERROR_CODE, LIQUID_CONTROL
from framework.immuno.immuno_constants import QC_LEVEL_2_LOT_NUMBER_STREP_A_SCHEME1
from framework.molecular.base_test_strep_a import BaseTestStrepA
EXPECTED_NUMBER_OF_LOOPS = 4

class TestStrepAQC(BaseTestStrepA):

    def test_strep_a_qc_max_loops(self):

        self.logging.info("*** Test Start: Strep-A simulated system test - QC.")

        self.strep_a_qc_set_up_with_no_fluid_move(lot_number=QC_LEVEL_2_LOT_NUMBER_STREP_A_SCHEME1)

        verdict, total_number_of_loops_executed = self.run_strep_a_sequence()

        self.complete_to_end()

        assert verdict, 'FAIL: Strep A failed to generate result'

        result = self._verify_sample_type_and_error_code(error_code_expected=NO_ERROR_CODE,
                                                         sample_type_expected=LIQUID_CONTROL)

        assert result, 'ERROR: Failed to verify Sample type and Error Code.'

        assert total_number_of_loops_executed == EXPECTED_NUMBER_OF_LOOPS, (
            "Expected LOOP COUNT: {}, ACTUAL LOOP COUNT: {}".format(EXPECTED_NUMBER_OF_LOOPS,
                                                                    total_number_of_loops_executed))

        self.logging.info("*** Test Complete: Strep-A simulated system test - Throat swab.")
