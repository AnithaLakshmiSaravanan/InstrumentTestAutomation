from framework.assay_general.TR_List import TestResultList
from framework.assay_general.base_test_general import BaseTestGeneral
from framework.util.type_wrappers import AttriDict

CONTROL_RES = AttriDict({"UNKNOWN": "0", "PASS": "1", "FAIL": "2"})

class TestResultNoObc(BaseTestGeneral):

    def test_result_no_obc(self):

        self.log_start("Check result on board control when no control")

        self.override_strip_barcode(7777777)
        self.execute_dry_lcf(lot_file="dry_lcf_lct/no_control_covid.lct",
                             assay="covidanti",
                             sample_type="nasal",
                             )
        tr_file = TestResultList().get_last_result()
        assert tr_file.result_x_option(0, "bRelevantOnBoardControlsValid") == CONTROL_RES.UNKNOWN

        self.log_complete()

