import re

from framework.assay_general.base_test_general import BaseTestGeneral
from framework.test.base_constants import OK_STATUS


class TestNvm(BaseTestGeneral):

    def get_pix_and_mes(self):
        log = self.wait_for_serial_output(OK_STATUS,
                                          wrapped_command="FILE DIR auditlog")
        return re.findall(r'(\d{8}\.[PM][IE][XS])', log)

    def test_nvm(self):
        self.log_start("Confirm that audit log, lot files and results survive a reboot")

        lot = 5000710
        self.override_strip_barcode(lot)
        self.execute_dry_lcf(lot_file='dry_lcf_lct/V7_DRY_CovidFluAB.lct',
                             assay='generic2',
                             sample_type='top',
                             )
        results_before_reboot = self.get_result_files()
        audit_log_length_before_reboot = self.get_audit_log_count()
        pixmes_before = self.get_pix_and_mes()
        self.check_lot_file_presence(lot)

        self.restart_uut()

        results_after_reboot = self.get_result_files()
        audit_log_length_after_reboot = self.get_audit_log_count()
        pixmes_after = self.get_pix_and_mes()
        self.check_lot_file_presence(lot)
        assert results_after_reboot == results_before_reboot, \
            "Expected to have same results present before and after reboot"
        assert audit_log_length_after_reboot > audit_log_length_before_reboot, \
            "Expected to have longer audit log after reboot"
        assert pixmes_before == pixmes_after, \
            "Expected to have same PIX and MES files before and after reboot"

        self.log_complete()
