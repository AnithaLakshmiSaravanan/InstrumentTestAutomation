from __future__ import absolute_import
from framework.test.nottest import nottest


from framework.assay_general.TR_File import TestResultFile
from framework.immuno.base_test_immuno import BaseTestImmuno, ERROR_IMMUNO_PROCESSING
from framework.immuno.immuno_constants import QC_LEVEL_2_LOT_NUMBER_COVID_AG_FLU
from framework.test.base_constants import TEST_COMPLETE, TEST_START
from tests_file_system.operator_utils import add_single_operator


class TestSequenceNumbers(BaseTestImmuno):
    def setup(self):
        super(TestSequenceNumbers, self).setup()
        self.current_psid = 0
        self.current_tsn = 0
        self.current_osn = 0

    def verify_mcu_stickies(self, expected_psid, expected_tsn, expected_osn,
                            actual_psid=None, actual_tsn=None, actual_osn=None):
        """Compare the actual values of PSID, TSN and OSN with expected, return true if all assertions pass"""
        if not actual_psid:
            actual_psid = self.current_psid
        if not actual_tsn:
            actual_tsn = self.current_tsn
        if not actual_osn:
            actual_osn = self.current_osn

        assert actual_psid == expected_psid, \
            "*** Current Patient search ID: {}, does not match expected: {}.".format(self.current_psid, expected_psid)
        assert actual_tsn == expected_tsn, \
            "*** Current Test Sequence Number: {}, does not match expected: {}.".format(self.current_tsn, expected_tsn)
        assert actual_osn == expected_osn, \
            "*** Current Operator Sequence Number: {}, does not match expected: {}.".format(self.current_osn,
                                                                                            expected_osn)

        return True

    def update_current_stickies(self):
        """ Retrieves the current Patient Search ID (psid), Test Sequence Number (tsn) and
        Operator Sequence Number (osn) into class variables.
        """
        sticky_values = self.get_stickies()
        self.current_psid = sticky_values["stickyPatientSearchId"]
        self.current_tsn = sticky_values["stickyTestSequenceNumber"]
        self.current_osn = sticky_values["stickyOperatorSequenceNumber"]

        return True

    @nottest
    def run_patient_test_and_return_stickies_from_result(self, tsn):
        lot_file = "molecular/ic_obc_override.bin"

        self.execute_dry_lcf(error_condition=ERROR_IMMUNO_PROCESSING,
                             lot_file=lot_file,
                             assay="fluvid-custom",
                             sample_type="nasal",
                             script_timeout=120), "Result not generated"

        pt_result = TestResultFile(tsn)
        self.logging.info("*** Patient Result populated.  PSID: {}, TSN: {}".format(pt_result.patient_search_id,
                                                                                    pt_result.tst_sequence_number))

        return int(pt_result.patient_search_id), int(pt_result.tst_sequence_number)

    @nottest
    def run_qc_test_and_return_stickies_from_result(self, tsn):
        lot_file = "molecular/ic_obc_override.bin"

        self.execute_dry_lcf(error_condition=ERROR_IMMUNO_PROCESSING,
                             lot_file=lot_file,
                             scan_lot_file=False,
                             qc_lot_number=QC_LEVEL_2_LOT_NUMBER_COVID_AG_FLU,
                             assay="fluvid-custom",
                             sample_type="nasal",
                             script_timeout=120), "Result not generated"
        qc_result = TestResultFile(tsn)
        self.logging.info("*** QC Result populated.  PSID: {}, TSN: {}".format(qc_result.patient_search_id,
                                                                               qc_result.tst_sequence_number))

        return int(qc_result.patient_search_id), int(qc_result.tst_sequence_number)

    def test_sequence_numbers(self):
        """  Test case V5P2-SSYSVRF-6657 in Jama
        """
        self.logging.info(
            TEST_START + "Test Sequence number, Operator Sequence Number and Patient Search ID increment as expected")

        self.update_current_stickies()

        expected_psid = self.current_psid
        expected_tsn = self.current_tsn
        expected_osn = self.current_osn

        psid_from_pt, tsn_from_pt = self.run_patient_test_and_return_stickies_from_result(self.current_tsn)
        # PSID increments after patient test is initiated before test result is generated
        expected_psid += 1
        self.verify_mcu_stickies(expected_psid, expected_tsn, expected_osn, actual_psid=psid_from_pt,
                                 actual_tsn=tsn_from_pt)

        # TSN increments after the test result is generated
        expected_tsn += 1
        self.update_current_stickies()
        self.verify_mcu_stickies(expected_psid, expected_tsn, expected_osn)

        self.restart_uut()

        self.update_current_stickies()
        self.verify_mcu_stickies(expected_psid, expected_tsn, expected_osn)

        psid_from_qc, tsn_from_qc = self.run_qc_test_and_return_stickies_from_result(self.current_tsn)
        self.verify_mcu_stickies(expected_psid, expected_tsn, expected_osn, actual_psid=psid_from_qc,
                                 actual_tsn=tsn_from_qc)

        # Expected TSN increments after QC result accepted.
        expected_tsn += 1
        self.update_current_stickies()
        self.verify_mcu_stickies(expected_psid, expected_tsn, expected_osn)

        self.restart_uut()

        self.update_current_stickies()
        self.verify_mcu_stickies(expected_psid, expected_tsn, expected_osn)

        add_single_operator()

        # OSN increments after an operator is added
        expected_osn += 1
        self.update_current_stickies()
        self.verify_mcu_stickies(expected_psid, expected_tsn, expected_osn)

        self.logging.info(TEST_COMPLETE +
                          "Test Sequence number, Operator Sequence Number and Patient Search ID increment as expected")
