from __future__ import absolute_import

import numpy

from framework.assay_general.TR_List import TestResultList
from framework.assay_general.constants import PLASMA_FILTER, NO_ERROR_CODE, PLASMA
from framework.immuno.base_test_crp import BaseTestCRP


class TestRangeThreshold(BaseTestCRP):

    def test_range_threshold(self):
        self.log_start("Qualitative: If Range Threshold Mode = Sensitivity, use high sensitivity value, if sensitivity value < threshold")

        self.override_strip_barcode(5000620)
        self.overwrite_and_program_new_lot_file(lct_file_path="qual_thresh_percent/threshold90_default_limits.lct")
        self.crp_setup_with_patient_details(sample='Plasma', ohct_filter=PLASMA_FILTER)
        verdict = self.run_crp_sequence()
        self.complete_to_end()
        assert verdict, 'CRP failed to generate result - Check if QOS is negative.'
        result = self._verify_sample_type_and_error_code(error_code_expected=NO_ERROR_CODE,
                                                         sample_type_expected=PLASMA)
        assert result, 'ERROR: Failed to verify Sample type and Error Code.'

        tr_file = TestResultList().get_last_result()
        assert tr_file.result_x_indicated_value_text(5) == "CRP 1", "Did not get expected quantitative result for zone 1"
        assert tr_file.result_x_display_position(5) == 6, "Expected qual result to be displayed"
        average = numpy.average([tr_file.result_x_raw_value(1), tr_file.result_x_raw_value(2)])
        selected = tr_file.result_x_raw_value(5)
        self.logging.info(f"Average of index 1/2: {average}\nSelected: {selected}")
        assert average < 90.0, "Expected average to be under 90"
        assert numpy.isclose(average, selected, atol=0.01), "Expected to select average of sensitivity"

        self.log_complete()
