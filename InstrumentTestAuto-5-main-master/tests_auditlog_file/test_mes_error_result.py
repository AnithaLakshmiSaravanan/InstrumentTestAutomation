"""
Automated V5P2-SSYSVRF-6144
 If Clot time cannot be determined, result, scan audit log MES files and audit.log show error

"""
from __future__ import absolute_import
import re

from framework.assay_general.Audit_Log_Mes_File import AuditLogFile
from framework.assay_general.TR_List import TestResultList
from framework.assay_general.constants import PLASMA_FILTER
from framework.inr.base_test_inr import BaseTestInr
from framework.inr.inr_constants import DIGIPOT_VALUES_T100, LOWER_INR_TIMES_T100
from framework.test.base_constants import TEST_START, TEST_COMPLETE, TEST_STEP
from tests_inr_additional.test_INR_T100_not_found import ERROR_LIFT_OFF_NOT_FOUND


class TestMESClotFailed(BaseTestInr):

    def generate_inr_hct_error(self):
        """
        Generate a patient test result with HCT error
        @return: None
        """
        self.inr_setup_no_patient()
        # NB we use the T100 values here, so we get the "no liftoff" that a bad sample would give in a wet test
        # this makes it match the original manual test. However, we cannot deduce from this that MES files
        # inherently give nan on bas samples, as if we use the standard DIGIPOT_VALUES and LOWER_INR_TIMES then
        # we will get a clot value number.
        verdict = self.run_inr_sequence_with_ohct(
            DIGIPOT_VALUES_T100, LOWER_INR_TIMES_T100, PLASMA_FILTER)
        assert not verdict, 'INR generated a result'
        self.catch_and_clear_hematocrit_out_of_range_error()
        self.complete_to_end()
        self.touch_ui_object(self.po.home_screen.logout_button)

    def generate_inr_no_liftoff_error(self):
        """
        Generate a patient test result with Lift off error
        @return: None
        """
        self.inr_setup_no_patient_plasma()
        self.run_inr_sequence_with_ohct(
            DIGIPOT_VALUES_T100, LOWER_INR_TIMES_T100, PLASMA_FILTER)
        self.wait_for_serial_output(
            ERROR_LIFT_OFF_NOT_FOUND,
            timeout=50
        )
        self.clear_error_and_complete_to_end()
        self.touch_ui_object(self.po.home_screen.logout_button)

    def test_mes_clot_failed(self):
        title = "Undetermined clot time gives error in mes and result"
        self.logging.info(TEST_START + title)

        self.logging.info(TEST_STEP + "Generate HCT error")
        self.generate_inr_hct_error()

        self.logging.info(TEST_STEP + "Check HCT error result file")
        result = self.get_results_from_last_tr()
        self.logging.info("RESULT A : {}".format(result))
        assert result[0] == 'Err' and result[1] == 'Err', "Expected two error results in result file"

        self.logging.info(TEST_STEP + "Check HCT mes file")
        result_number = TestResultList().get_last_result_number()
        mes_file = AuditLogFile("auditlog", int(result_number))
        self.logging.info("Error search: {}".format(mes_file.get_string("ERROR_OPTICAL_HCT_INVALID_SAMPLE_APPLIED")))
        clot = mes_file.get_string("RESULT ClotTime")
        self.logging.info("Clot time search: {}".format(clot))
        assert re.search(r'nans\s+\(ERROR_PT_LIFT_OFF_NOT_FOUND\)', clot), "Expected Not A Number for clot time"

        self.logging.info(TEST_STEP + "Check audit log")
        checklist = [("ERROR_OPTICAL_HCT_INVALID_SAMPLE_APPLIED | Test error code: 2105",
                      "HCT error code not found in audit.log")]
        self.auditlog_checklist(checklist)

        # Clear lot file for second test
        self.delete_file("lot/1000243.LCF")

        self.logging.info(TEST_STEP + "Generate lift off error")
        self.generate_inr_no_liftoff_error()

        self.logging.info(TEST_STEP + "Check lift off error result file")
        result = self.get_results_from_last_tr()
        self.logging.info("RESULT B: {}".format(result))
        assert result[0] != 'Err' and result[1] == 'Err', "Expected one error result in result file"

        self.logging.info(TEST_STEP + "Check lift off mes file")
        result_number = TestResultList().get_last_result_number()
        mes_file = AuditLogFile("auditlog", int(result_number))
        self.logging.info("Error search: {}".format(mes_file.get_string("ERROR_PT_LIFT_OFF_NOT_FOUND")))

        clot = mes_file.get_string("RESULT ClotTime")
        self.logging.info("Clot time search: {}".format(clot))
        assert re.search(r'nans\s+\(ERROR_PT_LIFT_OFF_NOT_FOUND\)', clot), "Expected Not A Number for clot time"

        hct = mes_file.get_string("Input HCT")
        self.logging.info("Input HCT: {}".format(hct))
        assert "HCT_INDICATES_PLASMA_OR_SERUM" in hct, "Expected plasma HCT level"

        assay_1 = mes_file.get_string("AssayNumber  1")
        assay_2 = mes_file.get_string("AssayNumber  2")
        self.logging.info("Assay 1: {}".format(assay_1))
        self.logging.info("Assay 2: {}".format(assay_2))
        assert "OK_STATUS" in assay_1, "Expected OK HCT status"
        assert "ERROR_PT_LIFT_OFF_NOT_FOUND" in assay_2, "Expected lift off error"

        self.logging.info(TEST_STEP + "Check audit log")
        checklist = [("ERROR_PT_LIFT_OFF_NOT_FOUND", "Liftoff error code not found in audit.log")] + checklist
        self.auditlog_checklist(checklist, ordered=True)

        self.logging.info(TEST_COMPLETE + title)
