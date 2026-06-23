
from __future__ import absolute_import
from parameterized import parameterized
from framework.molecular.base_test_strep_a import BaseTestStrepA

# test_purpose, number of expected loops"
EXPECTED_LOOP_COUNT = [("Early_result_generation_zero_loops", 0),
                       ("Early_result_generation_one_loop", 1),
                       ("Early_result_generation_two_loops", 2),
                       ("Early_result_generation_three_loops", 3)]

class TestStrepAEarlyResultGeneration(BaseTestStrepA):

    def setup(self):
        super(TestStrepAEarlyResultGeneration, self).setup_class()
        super(TestStrepAEarlyResultGeneration, self).setup()

    def teardown(self):
        super(TestStrepAEarlyResultGeneration, self).teardown_class()

    @parameterized.expand(EXPECTED_LOOP_COUNT)
    def test_strep_a_throat_swab_early_result_generation(self, test_purpose, number_of_expected_loops):
        """ Although this is a Strep A test, it passes only on normal rigs at the moment, not Ultra rigs """
        self.log_start("{}, number of expected loops {}".format(test_purpose, number_of_expected_loops))

        self.strep_a_setup_with_patient_details_no_fluid_move()

        verdict, total_number_of_loops_executed = self.run_strep_a_sequence(
                                                       number_of_loops_to_execute=number_of_expected_loops)
        self.complete_to_end()

        assert verdict, 'FAIL: Strep A failed to generate result'

        assert total_number_of_loops_executed == number_of_expected_loops, (
            "Expected LOOP COUNT: {}, ACTUAL LOOP COUNT: {}".format(number_of_expected_loops,
                                                                    total_number_of_loops_executed))

        self.log_complete()
