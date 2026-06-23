from __future__ import absolute_import
from framework.assay_general.base_test_general import BaseTestGeneral


class TestRangeThreshold(BaseTestGeneral):

    def test_range_threshold(self):
        self.log_start("If Range Threshold Mode = Sensitivity, use range value, if sensitivity value > threshold")

        self.override_strip_barcode(5000568)
        self.execute_dry_lcf(lot_file="dry_lcfs/range_result.lct",
                             assay="CRP",
                             sample_type="Plasma"
                             )

        results = self.get_results_from_last_tr()
        self.logging.info("Results: {}".format(results))
        assert results[3] == "15.1", "Did not get expected Range result in Result 4"
        assert results[5] == "15.1", "Did not get expected Range result in Result 6"

        self.log_complete()
