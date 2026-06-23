from __future__ import absolute_import

from parameterized import parameterized

from framework.assay_general.TR_List import TestResultList
from framework.assay_general.base_test_general import BaseTestGeneral, MINIMAL_PAUSE
from framework.assay_general.constants import (DEFAULT_STRIP_NUMBER, TEST_RESULT_SCREEN)
from framework.page_objects.quality_control import qc_level_2
from framework.test.base_constants import ASSERTION_ERROR, TEST_STEP

TEST_TYPE = "CRP"
SAMPLE_TYPE = "Plasma"
QC_LOT_NUM = "1000000000000162"
OHCTCHECK_FAILED = "RSP:{TYPE:OHCTCHECK, STATUS:ERROR_LOTFILE_LOTFILEINFO_CORRUPT"
ERROR_CODE_2234 = "ErrorCode=2234"
GUI_ERROR_MODAL = "{SOURCE:GUI,ID:0"

class TestCorruptLotDataRAM(BaseTestGeneral):
    """
        Test to verify if the lot file data or lot script is corrupted in RAM while a test is in progress, the test is
        aborted and result is Invalid. The commands CORRUPT_LOT_FILE and CORRUPT_SCRIPT are used in the lot scripts to
        corrupt the lot data and lot script respectively. Expected error is 108-2234.
        At time of writing POCBUG-2320 and 2321 are open. Test is written in such a way that the SRS can still pass.
        Once these bugs are fixed then the test should be extended to cover:
        - Error 108 (not 109) displayed,
        - After OK press error 108, test result screen displayed
        - No assertion error when returning to Home screen

        Scenarios:
        1 V5P2-SSYSREQ-15688 & V5P2-SSYSREQ-15689 Lot data is corrupted before OHCTCHECK command. OHCTCHECK runs accessor
          function to retrieve lot data from RAM, corrupted data is detected so script terminates.

        2 V5P2-SSYSREQ-15687 & V5P2-SSYSREQ-15686 Lot data is corrupted after accessor function used, so is detected at
          end of test.

        3 V5P2-SSYSREQ-15690 & V5P2-SSYSREQ-15691 Lot script is corrupted, and detected at end of test.
    """
    @classmethod
    def setup_class(cls, nfc_tag='', nfc_fail_hard=False, assay='inr', disable_spectro_cal_init=False):
        super(TestCorruptLotDataRAM, cls).setup_class()
        cls.do_login_user()

    @staticmethod
    def verify_script_terminates(log):
        assert OHCTCHECK_FAILED in log, ASSERTION_ERROR + "OHCTCHECK command did not fail"
        assert "DELAY 2500;" not in log, \
            ASSERTION_ERROR + "DELAY command was executed, script should have stopped running after OHCTCHECK fail"

    @staticmethod
    def verify_err_2234_is_result(log):
        # uncomment line below when POCBUG-2320 is fixed
        # assert ERROR_TEST_OPERATION_GUI in log, ASSERTION_ERROR + "Error 108 modal should have been displayed."
        assert ERROR_CODE_2234 in log, ASSERTION_ERROR + "Error 2234 should have occurred, but did not"
        assert TEST_RESULT_SCREEN in log, ASSERTION_ERROR + "Test result screen was not displayed"
        result = TestResultList().get_last_result()
        assert result.tst_error_code == 2234, ASSERTION_ERROR + "Result is not error 2234"

    # delete when POCBUGS are fixed
    def initiate_patient_tst(self, strip_lot, lot_file, test_type=TEST_TYPE, sample_type=SAMPLE_TYPE, script_timeout=90,
                             clear_timestamps=True):
        if strip_lot:
            self.override_strip_barcode(*strip_lot)

        if lot_file:
            if ".lct" in lot_file.lower():
                assert self.overwrite_and_program_new_lot_file(lct_file_path=lot_file)
            else:
                assert self.overwrite_and_program_new_lot_file(file1=lot_file,
                                                               file0="uom_error_case_binaries/file0.bin"), \
                    'Error programming new tag.'

        self._select_patient_test_from_home_screen()
        self._leave_patient_details_form()
        self._confirm_patient_no_details()
        self._open_door_and_insert_strip(scan_lot_file=bool(lot_file))
        self._select_sample_type(assay=test_type, sample_type=sample_type)
        self._wait_for_add_sample_indication(timeout=script_timeout, clear_timestamps=clear_timestamps)
        self._add_sample()
        return self._close_the_door()

    # delete when POCBUGS are fixed
    def initiate_dry_qc_tst(self, qc_lot_number, script_timeout=90, clear_timestamps=True):
        self._select_qc_test_from_home_screen()
        self._open_door_and_insert_strip(scan_lot_file=False)
        self._select_qc_level_and_qc_lot_number(qc_level=qc_level_2, lot_number=qc_lot_number)
        self._wait_for_add_sample_indication(timeout=script_timeout, clear_timestamps=clear_timestamps)
        self._add_sample()
        return self._close_the_door()

    # delete when POCBUGS are fixed
    def complete_tst_handling_errors(self):
        log = self.wait_for_serial_output(GUI_ERROR_MODAL, timeout=90, test_step=False)
        self.sleep(MINIMAL_PAUSE)
        self.logging.info(TEST_STEP + "Clear 109 error")
        self.touch_ui_object(self.po.errors.cancel_button_109_error)  # fudge due to pocbug TODO remove

        log += self._wait_for_test_result_screen()
        self._select_finish_from_test_results_screen()
        self._open_the_door()
        self._remove_a_strip()
        self._close_the_door()

        self.wait_for_serial_output(GUI_ERROR_MODAL, timeout=90, test_step=False)
        self.logging.info(TEST_STEP + "Clear ASSERT FAIL error")
        self.sleep(MINIMAL_PAUSE)
        self.touch_ui_object(self.po.errors.error_generic.ok_button_assert)
        self._wait_for_home_screen()

        return log

    @parameterized.expand([
        # Name, LCF, Lot number
        ("Accessor function detects corrupt lot file data", "lcf_errors/Dry_CRP_Corrupt_Before_OHCTCHECK_1665202.lct", "1665202"),
        ("End of test detects corrupt lot file data", "lcf_errors/Dry_CRP_Corrupt_After_OHCTCHECK_1665201.lct", "1665201"),
        ("End of test  detects corrupt lot script data", "lcf_errors/Dry_CRP_Corrupt_Script_1665203.lct", "1665203")
        ]
    )
    def test_corrupt_lot_data_during_test(self, name, lcf, lot_number):
        # While POCBUG-2321 is open, must be run on CI build.  When POCBUG is fixed can also run on Debug build.
        self.log_start("V5P2-SSYSVRF-16652 Error result if lot data or lot script becomes corrupt while test in "
                       "progress: {}".format(name), "Release-CI")

        self.logging.info(TEST_STEP + "Run a patient test")
        patient_log = self.initiate_patient_tst((lot_number, DEFAULT_STRIP_NUMBER), lcf)
        patient_log += self.complete_tst_handling_errors()
        # replace above lines with line below when POCBUG-2320 and POCBUG-2321 are fixed
        # patient_log = self.run_dry_patient_test(TEST_TYPE, SAMPLE_TYPE, strip_lot=(lot_number, DEFAULT_STRIP_NUMBER), lot_file=LCF)

        self.logging.info("********** PATIENT TEST LOG **********\n{}\n********** END LOG **********".format(patient_log))
        self.logging.info(TEST_STEP + "Verify patient test error modal & result")
        if "Accessor" in name:
            self.verify_script_terminates(patient_log)

        self.verify_err_2234_is_result(patient_log)

        self.logging.info(TEST_STEP + "Run a QC test ")
        qc_log = self.initiate_dry_qc_tst(QC_LOT_NUM)
        qc_log += self.complete_tst_handling_errors()
        # replace above lines with line below when POCBUG-2320 and POCBUG-2321 are fixed
        # qc_log = self.run_dry_qc_test(qc_lot_number=QC_LOT_NUM)

        self.logging.info("********** QC TEST LOG **********\n{}\n********** END LOG **********".format(qc_log))
        self.logging.info(TEST_STEP + "Verify QC test error modal & result")
        if "Accessor" in name:
            self.verify_script_terminates(qc_log)

        self.verify_err_2234_is_result(qc_log)

        self.log_complete()
