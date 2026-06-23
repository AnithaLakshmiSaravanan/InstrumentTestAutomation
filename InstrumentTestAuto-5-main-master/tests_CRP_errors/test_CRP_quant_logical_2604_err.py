from __future__ import absolute_import

import re

from parameterized import parameterized

from framework.assay_general.TR_List import TestResultList
from framework.assay_general.constants import ERROR_CODE_MAX_DIFF_EXCEEDED, PLASMA_FILTER, LIQUID_CONTROL, PLASMA, \
    QC_STATUS, LOGIN_SCREEN
from framework.immuno.base_test_crp import BaseTestCRP
from framework.immuno.immuno_constants import CRP_HEADER_FILE
from framework.test.base_constants import ASSERTION_ERROR, TEST_STEP

CRP_LOGICAL_PT_LCFS = [
    "crp_binaries/Master_CRP_1000243_LCF1_2604_Error_Bitfield2_Selected_Result.bin",
    "crp_binaries/Master_CRP_1000243_LCF2_2604_Error_Both_Bitfield_Selected_Result_file1.bin",
    "crp_binaries/Master_CRP_1000243_LCF3_2604_Error_Bitfield1_Compare1_CompSense1_Not_Result_file1.bin",
    "crp_binaries/Master_CRP_1000243_LCF4_2604_Error_Bitfield1_Compare1_CompSense2_Not_Result_file1.bin",
    "crp_binaries/Master_CRP_1000243_LCF6_2604_Error_Bitfield1_Compare2_CompSense2_Not_Result_file1.bin",
    "crp_binaries/Master_CRP_1000243_LCF8_2604_Error_Bitfield2_Compare2_CompSense2_Not_Result_file1.bin",
]

CRP_LOGICAL_QC_LCFS = [
    # LCF, QC Lot number, fQCOverall, ePassOrFailIfQCTestUse for each result block in result
    ("crp_binaries/Master_CRP_1000243_LCF5_2604_Error_Bitfield1_Compare2_CompSense1_Not_Result_file1.bin",
     "1001-0002-4300-0042", QC_STATUS["Error"], [QC_STATUS["Pass"], QC_STATUS["Pass"], QC_STATUS["Pass"],
                                                 QC_STATUS["Pass"], QC_STATUS["Pass"], QC_STATUS["Error"],
                                                 QC_STATUS["Pass"]]),
    ("crp_binaries/Master_CRP_1000243_LCF7_2604_Error_Bitfield2_Compare2_CompSense1_Not_Result_file1.bin",
     "1001-0002-4300-0042", QC_STATUS["Error"], [QC_STATUS["Pass"], QC_STATUS["Pass"], QC_STATUS["Pass"],
                                                 QC_STATUS["Pass"], QC_STATUS["Pass"], QC_STATUS["Error"],
                                                 QC_STATUS["Pass"]]),
]

"""
Test case V5P2-SSYSVRF-16163 in Jama
"""
class TestCRPQuantLogical2604Error(BaseTestCRP):

    def teardown(self):
        self.touch_ui_object(self.po.home_screen.logout_button, wait_for=LOGIN_SCREEN, test_step=True)
        self.delete_lot_files()


    @parameterized.expand(CRP_LOGICAL_PT_LCFS)
    def test_CRP_verify_logical_2604_error_patient(self, file1):

        assert self.overwrite_and_program_new_lot_file(file1=file1,
                                                       file0=CRP_HEADER_FILE), 'FAIL: Error programming new tag.'

        self.crp_setup_with_patient_details(sample='Plasma', ohct_filter=PLASMA_FILTER)

        verdict = self.run_crp_sequence()

        self.clear_error_and_complete_to_end()

        assert verdict, 'FAIL: CRP failed to generate result - Check if QOS is negative.'

        result = self._verify_sample_type_and_error_code(error_code_expected=ERROR_CODE_MAX_DIFF_EXCEEDED,
                                                         sample_type_expected=PLASMA)

        assert result, 'ERROR: Failed to verify Sample type and Error Code.'

    @parameterized.expand(CRP_LOGICAL_QC_LCFS)
    def test_CRP_verify_logical_2604_error_qc(self, file1, qc_lot, overall_qc_status, qc_statuses):

        assert self.overwrite_and_program_new_lot_file(file1=file1,
                                                       file0=CRP_HEADER_FILE), 'FAIL: Error programming new tag.'

        self.qc_setup_crp_scheme1(ohct_filter=PLASMA_FILTER)

        verdict = self.run_crp_sequence()

        self.clear_error_and_complete_to_end()

        assert verdict, 'QC test failed'

        result = self._verify_sample_type_and_error_code(error_code_expected=ERROR_CODE_MAX_DIFF_EXCEEDED,
                                                         sample_type_expected=LIQUID_CONTROL)
        assert result, 'ERROR: Failed to verify Sample type and Error Code.'

        self.logging.info(TEST_STEP + "Verify QC lot number & status'")
        qc_result = TestResultList().get_last_result()

        assert qc_result.full_qc_number == qc_lot, \
            ASSERTION_ERROR + "QC lot number expected {} actual {}".format(qc_lot, qc_result.full_qc_number)
        assert qc_result.overall_qc_status == overall_qc_status, \
            ASSERTION_ERROR + "QC status expected {} actual {} ".format(overall_qc_status, qc_result.overall_qc_status)
        i = 0
        for ex_status in qc_statuses:
            act_status = qc_result.result_x_qc_pass_or_fail(i)
            assert act_status == ex_status, \
                ASSERTION_ERROR + "QC Pass/Fail {}: expected {} actual {}".format(i, ex_status, act_status)
            i += 1
