import re

from framework.assay_general.TR_List import TestResultList
from framework.assay_general.base_test_general import BaseTestGeneral

EXPECTED_FIELDS = {
    'assayName': "OBC",
    'qualitativeResultText': "Valid",
    'readingNumber': '3',
    'nAssayNumber': '3',
    'eDisplayPosition': '3',
    'eAssayFunction': '3',
}

class TestObcDisplayable(BaseTestGeneral):
    # Automating V5P2-SSYSVRF-7331

    def count_history_results(self):
        self.logging.info("See what is shown on result history")
        self.touch_ui_object(self.po.home_screen.result_history_button)
        log = self.wait_for_serial_output("LOG: found")
        self.touch_ui_object(self.po.shared_objects.home_button)
        match = re.search(r"LOG: found (\d+) results", log)
        return int(match.group(1))

    def test_obc_displayable(self):
        self.log_start("Test displayable OBC")

        self.do_login_user()
        self.run_dry_patient_test(lot_file="dry_lcfs/only_control_displayable.lct",
                                  test_type="ddimer",
                                  sample_type="plasma",
                                  strip_lot=425
                                  )
        tr_file = TestResultList().get_last_result()
        result=tr_file._convert_config_to_dict()
        for field, expected in EXPECTED_FIELDS.items():
            assert result['RESULT_2'][field.lower()] == expected, (
                "Result field {} did not match expected data {}".format(field, expected))
        assert result['MEASUREMENTS']['testerrorcode'] == '0', "Expected test to complete without error"

        results = self.count_history_results()
        assert results == 1, "Expected one result on history page"

        self.log_complete()
