from framework.assay_general.TR_List import TestResultList
from framework.assay_general.base_test_general import BaseTestGeneral
from framework.page_objects.quality_control import qc_level_1, qc_level_2

LOT_FILE_BLOCK_SETTINGS = {
    'Level 1': {
        'RESULT_1': {
            'normalQcUpperText': "31.0",
            'normalQcLowerText': "21.0",
        },
        'RESULT_5': {
            'normalQcUpperText': "5.0",
            'normalQcLowerText': "4.1",
        },
    },
    'Level 2': {
        'RESULT_1': {
            'normalQcUpperText': "54.0",
            'normalQcLowerText': "40.0",
        },
        'RESULT_5': {
            'normalQcUpperText': "9.0",
            'normalQcLowerText': "5.8",
        },
    }
}


class TestQCLimitsInResult(BaseTestGeneral):

    def check_result(self, expected, result):
        for tr_block, fields in expected.items():
            for field, expected_text in fields.items():
                assert result[tr_block][field.lower()] == expected_text, \
                    "Block {} Field {} not as expected".format(tr_block, field)

    def test_qc_limits_in_result(self):
        # automating V5P2-SSYSREQ-14946, which limits apply to which result

        self.log_start("Check that QC solution block selects result to apply limits")

        self.do_login_user()
        self.logging.info("Do QC Level 1")
        self.run_dry_qc_test(lot_file="dry_lcfs/dry_hba1c_qc_result.lct",
                             qc_lot_number="1000-0000-0100-0051",
                             strip_lot=("9876543", "10001"),
                             clear_timestamps=True,
                             qc_level=qc_level_1,
                             )
        tr_file = TestResultList().get_last_result()
        tr_dict = tr_file._convert_config_to_dict()
        self.check_result(LOT_FILE_BLOCK_SETTINGS['Level 1'], tr_dict)

        self.logging.info("Do QC Level 2")
        self.run_dry_qc_test(
                             qc_lot_number="1000-0000-0100-0052",
                             strip_lot=("9876543", "10001"),
                             clear_timestamps=True,
                             qc_level=qc_level_2,
                             )

        tr_file = TestResultList().get_last_result()
        tr_dict = tr_file._convert_config_to_dict()
        self.check_result(LOT_FILE_BLOCK_SETTINGS['Level 2'], tr_dict)

        self.log_complete()
