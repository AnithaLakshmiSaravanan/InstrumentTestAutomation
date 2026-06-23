from __future__ import absolute_import
from framework.immuno.immuno_constants import THROAT_SWAB, ASSAY_NR_1, ASSAY_NR_2
from framework.molecular.base_test_strep_a import BaseTestStrepA

class TestStrepACalibrateResults(BaseTestStrepA):

    def test_strep_a_calibrate_results(self):

        self.strep_a_setup_with_patient_details_no_fluid_move()

        verdict, total_number_of_loops_executed = self.run_strep_a_sequence(number_of_loops_to_execute=1)

        self.complete_to_end()

        assert verdict, 'FAIL: Strep A failed to generate result'

        assay_params = self._get_cal_information_from_auditlog_file(num_of_assays=2,
                                                                    sample_type=THROAT_SWAB,
                                                                    hct_assay=False)

        error_message = "FAIL: Calibration not applied correctly to assay index {} measured signal."

        assert self.compare_calculated_assay_calibration(assay_params[0], ASSAY_NR_1), error_message.format(ASSAY_NR_1)

        assert self.compare_calculated_assay_calibration(assay_params[1], ASSAY_NR_2), error_message.format(ASSAY_NR_2)
