from framework.assay_general.TR_List import TestResultList
from framework.assay_general.base_test_general import BaseTestGeneral

class TestSenseSwitch(BaseTestGeneral):

    def test_sense_switch(self):
        self.log_start("Sense Switch Range Threshold")
        self.override_strip_barcode(5000568)

        self.execute_dry_lcf(
            lot_file='dry_lcfs/sense_switch.lct',
            assay='CRP',
            sample_type='plasma',
        )

        tr_file = TestResultList().get_last_result()
        # High sens result rounds to 0.4, Range result rounds to 0.3, so 0.4 confirms that HS result is selected
        # by the selected sense switch mode in the LCF
        assert tr_file.result_x_indicated_value_text(5) == "0.4", "Expected result 0.4"
        # If result is displayed, display pos is equal to result number (1-based)
        assert tr_file.result_x_display_position(5) == 6, "Expected result to be displayable"
        # Double check that raw value is NOT the Range value
        assert tr_file.result_x_raw_signal_value(5) != tr_file.result_x_raw_signal_value(3), \
            "Expected result to NOT be the Range result"

        self.log_complete()
