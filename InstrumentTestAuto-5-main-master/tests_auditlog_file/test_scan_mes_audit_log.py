from __future__ import absolute_import
from framework.assay_general.Audit_Log_Mes_File import AuditLogFile
from framework.assay_general.TR_List import TestResultList
from framework.assay_general.base_test_general import BaseTestGeneral
from framework.test.base_constants import TEST_START, TEST_STEP, TEST_COMPLETE, ASSERTION_ERROR


class TestScanMESAuditLog(BaseTestGeneral):
    """
    The assay measurement shall be recorded prior to the application of the LOT file look up table for each assay scan.
      (this is stored in the MES file)
    """

    def test_scan_mes_audit_log(self):
        self.logging.info(TEST_START + "V5P2-SSYSVRF-16605 Scans audit log contains assay result before calibration curve applied")

        # The LCF in use has set 'raw' (pre-calibration) result values set in the script by the CHANNEL_SUBTRACTION
        # command. These values are the 'in' values from the .MES file.  The LCF also has set 'out' (post-calibration)
        # values as flat line cal curves are stored. This is why we can hard code expected results as below.
        EXPECTED_RESULTS = [
            {"Assay": 2, "In": 5.0, "Out": 5.0},
            {"Assay": 3, "In": 5.0, "Out": 5.0},
            {"Assay": 4, "In": 5.0, "Out": 1551.199},
            {"Assay": 5, "In": 5.0, "Out": 5.0},
            {"Assay": 6, "In": 5.0, "Out": 200.0},

        ]

        self.do_login_user()
        self.run_dry_patient_test(test_type="ddimer", sample_type="plasma", strip_lot=("9876543", "123456"),
                                  lot_file="dry_lcf_lct/Dry_HbA1c_v12_FixedCurve.lct")


        self.logging.info(TEST_STEP + "Open mes file")
        result_number = TestResultList().get_last_result_number()
        mes_file = AuditLogFile("auditlog", int(result_number))

        for assay in EXPECTED_RESULTS:
            assert mes_file.raw_optical_signal_value(assay['Assay']) == assay['In'], (
                    ASSERTION_ERROR + "Assay {} expected value {} in, got {}".format(assay['Assay'],
                                                                                     assay['In'],
                                                                                     mes_file.raw_optical_signal_value(assay['Assay'])
                                                                                     ))
            assert mes_file.optical_signal_value(assay['Assay']) == assay['Out'], (
                    ASSERTION_ERROR + "Assay {} expected value {} out, got {}".format(assay['Assay'],
                                                                                      assay['Out'],
                                                                                      mes_file.optical_signal_value(assay['Assay'])
                                                                                      ))

        self.logging.info(TEST_COMPLETE + "V5P2-SSYSVRF-16605 Scans audit log contains assay result before calibration curve applied")
