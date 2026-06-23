from __future__ import absolute_import
from framework.assay_general.constants import (WHOLE_BLOOD_FILTER, PLASMA_FILTER, SCRIPT_COMPLETE)
from framework.immuno.base_test_ddimer import BaseTestDDimer
from framework.test.base_constants import ASSERTION_ERROR, TEST_STEP


class TestOHCTCHECK(BaseTestDDimer):

    @classmethod
    def setup_class(cls, **kwargs):
        super(TestOHCTCHECK, cls).setup_class(nfc_tag="valid_ohctcheck_tag_1000243.txt")

    def test_ohctcheck(self):
        """
        Jama V5P2-SSYSVRF-15153
        Test case was a copy of test_DDIMER_hct_out_of_range.py but moved the LCF so we keep the one with OHCTCHECK in
        the script even if the D-Dimer LCF for system tests is updated.
        """
        LINE_AFTER_OHCTCHECK = "SCR---[L 63]"  # OHCTCHECK command is on line 62, so line 63 should not be executed
        self.log_start("Test OHCTCHECK will abort the test if HCT is out of range.", "Release-CI")

        self.logging.info(TEST_STEP + "Run for patient test")
        self.ddimer_setup_no_patient_details(sample='Capillary', ohct_filter=PLASMA_FILTER, expect_hct_fail=True)
        pt_log = self.wait_for_serial_output(SCRIPT_COMPLETE, error_condition=LINE_AFTER_OHCTCHECK)
        self.catch_and_clear_hematocrit_out_of_range_error()
        self.complete_to_end()

        assert pt_log, ASSERTION_ERROR + "Script continued after OHCTCHECK"
        assert "RSP:{TYPE:OHCTCHECK, STATUS:ERROR_OPTICAL_HCT_INVALID_SAMPLE_APPLIED" in pt_log, (
                ASSERTION_ERROR + "OHCTCHECK error not found")

        self.logging.info(TEST_STEP + "Run for QC test")
        self.qc_setup_ddimer_scheme1(log_in=False, ohct_filter=WHOLE_BLOOD_FILTER, expect_hct_fail=True,
                                     scan_lot_file=False)
        qc_log = self.wait_for_serial_output(SCRIPT_COMPLETE, error_condition=LINE_AFTER_OHCTCHECK)
        self.catch_and_clear_hematocrit_out_of_range_error()
        self.complete_to_end()

        assert qc_log, ASSERTION_ERROR + "Script continued after OHCTCHECK"
        assert "RSP:{TYPE:OHCTCHECK, STATUS:ERROR_OPTICAL_HCT_INVALID_SAMPLE_APPLIED" in qc_log, (
                ASSERTION_ERROR + "OHCTCHECK error not found")

        self.log_complete()
