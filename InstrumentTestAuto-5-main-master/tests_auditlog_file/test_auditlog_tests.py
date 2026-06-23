from __future__ import absolute_import
from framework.assay_general.base_test_general import BaseTestGeneral
from framework.immuno.base_test_immuno import ERROR_IMMUNO_PROCESSING
from framework.immuno.immuno_constants import QC_LEVEL_2_LOT_NUMBER_COVID_AG_FLU


class TestAuditLogTests(BaseTestGeneral):

    @classmethod
    def setup_class(cls, **kwargs):
        pass  # Performed as part of "test setup"

    @classmethod
    def teardown_class(cls, **kwargs):
        pass  # Performed as part of "test teardown"

    def setup(self):
        """Always run at the start of each test"""
        super(TestAuditLogTests, self).setup_class(nfc_tag="")
        super(TestAuditLogTests, self).setup()

    def teardown(self):
        """Always run at the end of each test"""
        super(TestAuditLogTests, self).teardown_class()

    def test_auditlog_patient(self):
        description = "Check audit log entry for patient tests"
        self.logging.info("*** Test Started: {}".format(description))

        assert self.execute_dry_lcf(error_condition=ERROR_IMMUNO_PROCESSING,
                                    lot_file="dry_lcfs/successive_loops_file1.bin",
                                    assay="CRP", sample_type="PLASMA",
                                    script_timeout=150), "Result not generated"

        tsn = self.get_results_tsn()[-1]
        expected_tsn = "INFO | Test sequence number: {}".format(tsn)

        AUDITLOG_PATTERNS = [
            (expected_tsn, "Sequence number missing",),
            ("INFO | User selected a Patient Test", "Patient test log missing"),
            ("INFO | Test is now executing.", "Test executing missing"),
            ("OK_STATUS | Test error code: 0", "Test error code non-zero")
        ]
        self.auditlog_checklist(AUDITLOG_PATTERNS)
        self.logging.info("*** Test Complete: {}".format(description))

    def test_auditlog_qc(self):
        description = "Check audit log entry for QC tests"
        self.logging.info("*** Test Started: {}".format(description))

        assert self.execute_dry_lcf(error_condition=ERROR_IMMUNO_PROCESSING,
                                    lot_file="molecular/ic_obc_override.bin",
                                    scan_lot_file=True,
                                    assay="fluvid-custom",
                                    sample_type="nasal",
                                    script_timeout=120,
                                    qc_lot_number=QC_LEVEL_2_LOT_NUMBER_COVID_AG_FLU
                                    ), "Result not generated"
        tsn = self.get_results_tsn()[-1]
        expected_tsn = "INFO | Test sequence number: {}".format(tsn)

        AUDITLOG_PATTERNS = [
            (expected_tsn, "Sequence number missing",),
            ("INFO | User selected a QC Test.", "QC test missing",),
            ("OK_STATUS | Test error code: 0", "Test error code non-zero")
        ]
        self.auditlog_checklist(AUDITLOG_PATTERNS)
        self.logging.info("*** Test Complete: {}".format(description))
