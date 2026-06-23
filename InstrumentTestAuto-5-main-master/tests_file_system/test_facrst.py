"""
Automated V5P2-SSYSVRF-9934. Covers specifically removal of test result files and lot files.

Covers V5P2-SSYSREQ-14515, V5P2-SSYSREQ-14518, V5P2-SSYSREQ-14519

Other tests covering aspects of factory reset include:
test_user_operators.py
test_pwdrst_storage.py
test_critical_reset.py
test_srs_4250_factory_reset.py
test_unit_display_options_factory_reset.py
and others
"""
from __future__ import absolute_import
import re

from framework.assay_general.base_test_general import BaseTestGeneral
from framework.assay_general.constants import SCRIPT_RUNNER_ERROR
from framework.test.base_constants import TEST_START, TEST_COMPLETE



class TestFactoryReset(BaseTestGeneral):

    def count_lot_files(self):
        lot_files_resp = self.file_dir("lot")
        return len(re.findall(r".LCF", lot_files_resp))

    def count_result_files(self):
        dat_files_resp = self.file_dir("results")
        return len(re.findall(r".dat", dat_files_resp))

    def is_auditlog_superset(self, old, new):
        """
        Check if new auditlog is superset of old audit log.
        NB we skip last one as its the response code from the FILE PRINT command
        @param old: list of str: lines of previous audit log
        @param new: list of str: lines of new audit log
        @return: boolean
        """
        for i in range(len(old)-1):
            if old[i] != new[i]:
                self.logging.info("Found audit log mismatch on line {}\nOld: {}\nNew: {}".format(i, old[i], new[i]))
                return False
        return True

    def test_factory_reset(self):
        title = "Smoke test of factory reset"
        self.logging.info(TEST_START + title)

        self.override_strip_barcode(1000005)
        self.execute_dry_lcf(lot_file="dry_lcf_lct/V13-DRY-HbA1c-inRange-UoM_1000005.lct",
                             sample_type="capillary",
                             assay="HbA1c",
                             error_condition=SCRIPT_RUNNER_ERROR
                             )
        assert self.count_lot_files() > 0, "No lot files installed before factory reset"
        assert self.count_result_files() > 0, "No results files on Instrument before factory reset"
        pre_reset_audit_log = self.read_auditlog_file()

        self.factory_reset()

        self.logging.info("Checking results and lot files have been deleted")
        assert self.count_lot_files() == 0, "Unexpected lot files installed after factory reset"
        assert self.count_result_files() == 0, "Unexpected results files on Instrument after factory reset"
        post_reset_audit_log = self.read_auditlog_file()
        assert self.is_auditlog_superset(pre_reset_audit_log, post_reset_audit_log), \
            "Audit log after reset does not contain all previous lines"

        self.logging.info(TEST_COMPLETE + title)
