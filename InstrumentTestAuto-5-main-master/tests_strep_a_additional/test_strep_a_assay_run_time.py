from __future__ import absolute_import
from framework.assay_general.constants import NO_ERROR_CODE
from framework.immuno.immuno_constants import THROAT_SWAB
from framework.molecular.base_test_strep_a import BaseTestStrepA
EXPECTED_NUMBER_OF_LOOPS = 4
EXPECTED_ASSAY_RUN_TIME_SECS = 900

class TestStrepARunTime(BaseTestStrepA):

    def test_strep_a_throat_swab_max_loops(self):

        self.logging.info("*** Test Start: Strep-A simulated system test - Throat swab: Assay run time.")

        _, time_stamps = self.strep_a_setup_with_patient_details_no_fluid_move()

        verdict, total_number_of_loops_executed = self.run_strep_a_sequence(number_of_loops_to_execute=EXPECTED_NUMBER_OF_LOOPS)

        time_end_of_test = self.complete_to_end()

        assert verdict, 'FAIL: Strep A failed to generate result'

        time_before_strip_prep = time_stamps[0]
        time_before_add_sample = time_stamps[1]

        run_times = self.return_assay_run_times(time_before_strip_prep,
                                                time_before_add_sample,
                                                time_end_of_test)

        time_taken_for_patient_test_after_sample_addition = run_times[
            "time_taken_for_patient_test_after_sample_addition"]

        error_message = ("time taken for the test after sample addition {} seconds is greater than the time "
                         "specified in the requirement: {} seconds"
                         .format(time_taken_for_patient_test_after_sample_addition, EXPECTED_ASSAY_RUN_TIME_SECS))

        assert time_taken_for_patient_test_after_sample_addition <= EXPECTED_ASSAY_RUN_TIME_SECS, error_message

        self.write_assay_run_times_to_csv(data_to_write=run_times, file_name="run_times_STREP_A")

        self.logging.info("*** Test Complete: Strep-A simulated system test - Throat swab: Assay run time.")
