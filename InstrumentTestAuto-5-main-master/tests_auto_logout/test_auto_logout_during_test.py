from framework.assay_general.TR_List import TestResultList
from framework.assay_general.base_test_general import BaseTestGeneral
from framework.assay_general.constants import LOGIN_SCREEN, MODAL_ERROR_117_GUI, RESULT_AUTO_SAVED, MODAL_ERROR_033_GUI, \
    ERROR_CODE_DOOR_OPEN
from framework.config.ui_strings import UI_STRINGS
from framework.page_objects.alerts.alert044_strip_not_sealed import confirm_button_alert044
from framework.page_objects.quality_control import qc_level_2, qc_level_1
from framework.test.base_constants import TEST_STEP, ASSERTION_ERROR

STRIP_NOT_SEALED_MODAL = "EVENT:{SOURCE:GUI,ID:0,NAME:Test strip not sealed"

LCF_DIRECTORY = "dry_lcf_lct/"

LCF_OBC_ERROR = f"{LCF_DIRECTORY}Dry_Fluvid_v13_Error117-4001-OBCfail_S-RD-REP-05830_43.lct"
LCF_OBC_ERROR_LOT_NUMBER = "6001101"

LCF_NO_ERROR = f"{LCF_DIRECTORY}DRY_CRP_v12_PTInRange155_QCL1L2Pass_LongRun.lct"
LCF_NO_ERROR_LOT_NUMBER = "5000769"

LCF_TEMP_ERROR_BEFORE_SAMPLE = f"{LCF_DIRECTORY}Dry_DDimer_v13_MaxAmbientTemp20C-Error033-3507_37.lct"
LCF_TEMP_ERROR_LOT_NUMBER = "1234567"

LCF_SEAL_ALERT_BEFORE_SAMPLE = f"{LCF_DIRECTORY}seal_failure_before_fill_1234568.lct"
LCF_SEAL_LOT_NUMBER = "1234568"

AUTO_LOGOUT_TIME = 150  # seconds or 2.5 minutes

ERROR_TEST_CONTROL_FAIL = 4001

class TestAutoLogoutDuringTest(BaseTestGeneral):
    """
    Test auto-logout after error or severe alert during test processing, verifying that
    results are auto-saved or not as expected
    Duration: ~30 minutes
    """
    @classmethod
    def setup_class(cls, **kwargs):
        super(TestAutoLogoutDuringTest, cls).setup_class(**kwargs)

        cls.logging.info("*** Setup Class: Set auto-logout time")
        cls.set_autologout_time(mins=2)

    def setup(self):
        super(TestAutoLogoutDuringTest, self).setup()

        self.do_login_user()

    def teardown(self):
        self.remove_strip_and_close_door()

    def apply_sample_close_door(self):
        self._wait_for_add_sample_indication(timeout=90, clear_timestamps=True)
        self._add_sample()
        self._close_the_door()

    def initiate_dry_patient_tst(self, strip_lot, lot_file, test_type, sample_type):
        """
        Initiate a patient test using a dry lot cal file. Must be called from Home screen, and it will finish on the
        'Processing test...' screen
         @param strip_lot: str: Lot number to use
         @param lot_file: str: Path to the lot file to use
         @param test_type: str: Type of test, used to choose sample type
         @param sample_type: str: Sample type to select
        """
        self.override_strip_barcode(strip_lot)

        assert self.overwrite_and_program_new_lot_file(lct_file_path=lot_file)

        self._select_patient_test_from_home_screen()
        self._leave_patient_details_form()
        self._confirm_patient_no_details()
        self._open_door_and_insert_strip(scan_lot_file=bool(lot_file))
        self._select_sample_type(assay=test_type, sample_type=sample_type)


    def initiate_dry_qc_tst(self, qc_lot_number, qc_level=qc_level_2):
        """
        Initiate a QC test using a dry lot cal file. Must be called from Home screen, and it will finish on
        'Processing test...' screen
        @param qc_lot_number: str: QC lot number to enter, without hyphens e.g. 1000000000000161
        @param qc_level: page object: which qc level to select
        """
        self._select_qc_test_from_home_screen()
        self._open_door_and_insert_strip(scan_lot_file=False)
        self._select_qc_level_and_qc_lot_number(qc_level=qc_level, lot_number=qc_lot_number)

    def test_auto_logout_invalid_autosave(self):
        self.log_start("V5P2-UIRSSYS-58 System error result auto-saved after auto logout")

        self.logging.info(TEST_STEP + "Run patient test")
        self.initiate_dry_patient_tst(
            strip_lot=LCF_OBC_ERROR_LOT_NUMBER,
            lot_file=LCF_OBC_ERROR,
            test_type="fluvid_clinical",
            sample_type="nasal_swab")
        self.apply_sample_close_door()
        self.wait_for_serial_output(MODAL_ERROR_117_GUI, timeout=90, test_step=True)

        self.logging.info(TEST_STEP + "Wait for auto-logout to complete - patient test")
        self.wait_for_serial_output(LOGIN_SCREEN, timeout=AUTO_LOGOUT_TIME)

        self.logging.info(TEST_STEP + "Verify patient test result has all expected parameters")
        result = TestResultList().get_last_result()
        assert result.tst_error_code == ERROR_TEST_CONTROL_FAIL, \
            f"{ASSERTION_ERROR}Expected patient result error code to be {ERROR_TEST_CONTROL_FAIL}, but got {result.tst_error_code}"
        assert result.user_accept_reject == 1, \
            f"{ASSERTION_ERROR}Expected patient result to be Accepted (1), but got {result.user_accept_reject}"
        assert result.autosaved == 1, \
            f"{ASSERTION_ERROR}Expected patient result to be auto-saved (1), but got {result.autosaved}"
        assert result.free_form_comment_text == RESULT_AUTO_SAVED, \
            f"{ASSERTION_ERROR}Expected patient result comment to be '{RESULT_AUTO_SAVED}', but got '{result.free_form_comment_text}'"

        self.logging.info(TEST_STEP + "Remove strip then login again after auto-logout")
        self._open_the_door()
        self.remove_strip_and_close_door()
        self.do_login_user()

        self.logging.info(TEST_STEP + "Run QC test")
        self.initiate_dry_qc_tst(qc_lot_number="2165000000045576")
        self.apply_sample_close_door()
        self.wait_for_serial_output(MODAL_ERROR_117_GUI, timeout=90, test_step=True)

        self.logging.info(TEST_STEP + "Wait for auto-logout to complete - QC test")
        self.wait_for_serial_output(LOGIN_SCREEN, timeout=AUTO_LOGOUT_TIME)

        self.logging.info(TEST_STEP + "Verify QC test result has all expected parameters")
        result = TestResultList().get_last_result()
        assert result.tst_error_code == ERROR_TEST_CONTROL_FAIL, \
            f"{ASSERTION_ERROR}Expected qc result error code to be {ERROR_TEST_CONTROL_FAIL}, but got {result.tst_error_code}"
        assert result.user_accept_reject == 1, \
            f"{ASSERTION_ERROR}Expected qc result to be Accepted (1), but got {result.user_accept_reject}"
        assert result.autosaved == 1, \
            f"{ASSERTION_ERROR}Expected qc result to be auto-saved (1), but got {result.autosaved}"
        assert result.free_form_comment_text == RESULT_AUTO_SAVED, \
            f"{ASSERTION_ERROR}Expected qc result comment to be '{RESULT_AUTO_SAVED}', but got '{result.free_form_comment_text}'"

        self._open_the_door()  # need to open the door so strip can be removed on teardown
        self.log_complete()

    def test_auto_logout_use_error_autosave(self):
        self.log_start("V5P2-UIRSSYS-554 Door opened too early USE ERROR result auto-saved after auto logout")

        self.logging.info(TEST_STEP + "Run patient test and open door while processing")
        self.initiate_dry_patient_tst(
            strip_lot=LCF_NO_ERROR_LOT_NUMBER,
            lot_file=LCF_NO_ERROR,
            test_type="covidanti",
            sample_type="nasal_swab")
        self.apply_sample_close_door()
        self._open_the_door(wait_for=UI_STRINGS.MODAL_ERROR_002_GUI)

        self.logging.info(TEST_STEP + "Wait for auto-logout to complete - patient test")
        self.wait_for_serial_output(LOGIN_SCREEN, timeout=AUTO_LOGOUT_TIME)

        self.logging.info(TEST_STEP + "Verify patient test result has all expected parameters")
        result = TestResultList().get_last_result()
        assert str(result.tst_error_code) == ERROR_CODE_DOOR_OPEN, \
            f"{ASSERTION_ERROR}Expected patient result error code to be {ERROR_CODE_DOOR_OPEN}, but got {result.tst_error_code}"
        assert result.user_accept_reject == 1, \
            f"{ASSERTION_ERROR}Expected patient result to be Accepted (1), but got {result.user_accept_reject}"
        assert result.autosaved == 1, \
            f"{ASSERTION_ERROR}Expected patient result to be auto-saved (1), but got {result.autosaved}"
        assert result.free_form_comment_text == RESULT_AUTO_SAVED, \
            f"{ASSERTION_ERROR}Expected patient result comment to be '{RESULT_AUTO_SAVED}', but got '{result.free_form_comment_text}'"

        self.logging.info(TEST_STEP + "Remove strip then login again after auto-logout")
        self.remove_strip_and_close_door()
        self.do_login_user()

        self.logging.info(TEST_STEP + "Run QC test and open door while processing")
        self.initiate_dry_qc_tst(qc_lot_number="1000000000000162")
        self.apply_sample_close_door()
        self._open_the_door(wait_for=UI_STRINGS.MODAL_ERROR_002_GUI)

        self.logging.info(TEST_STEP + "Wait for auto-logout to complete - QC test")
        self.wait_for_serial_output(LOGIN_SCREEN, timeout=AUTO_LOGOUT_TIME)

        self.logging.info(TEST_STEP + "Verify QC test result has all expected parameters")
        result = TestResultList().get_last_result()
        assert str(result.tst_error_code) == ERROR_CODE_DOOR_OPEN, \
            f"{ASSERTION_ERROR}Expected qc result error code to be {ERROR_CODE_DOOR_OPEN}, but got {result.tst_error_code}"
        assert result.user_accept_reject == 1, \
            f"{ASSERTION_ERROR}Expected qc result to be Accepted (1), but got {result.user_accept_reject}"
        assert result.autosaved == 1, \
            f"{ASSERTION_ERROR}Expected qc result to be auto-saved (1), but got {result.autosaved}"
        assert result.free_form_comment_text == RESULT_AUTO_SAVED, \
            f"{ASSERTION_ERROR}Expected qc result comment to be '{RESULT_AUTO_SAVED}', but got '{result.free_form_comment_text}'"

        self.log_complete()

    def test_auto_logout_error_no_autosave(self):
        self.log_start("V5P2-UIRSSYS-57 No result auto-saved after auto logout before sample application - temp error")

        patient_test_sequence_number = self.get_tsn_of_next_test()
        self.logging.info(TEST_STEP + "Run patient test")
        self.initiate_dry_patient_tst(
            strip_lot=LCF_TEMP_ERROR_LOT_NUMBER,
            lot_file=LCF_TEMP_ERROR_BEFORE_SAMPLE,
            test_type="ddimer",
            sample_type="plasma")
        self.wait_for_serial_output(MODAL_ERROR_033_GUI, timeout=90, test_step=True)

        self.logging.info(TEST_STEP + "Wait for auto-logout to complete - patient test")
        self.wait_for_serial_output(LOGIN_SCREEN, timeout=AUTO_LOGOUT_TIME)

        self.logging.info(TEST_STEP + "Verify patient test result was not saved")
        assert patient_test_sequence_number not in TestResultList().get_list_of_results(), (
                ASSERTION_ERROR + "Patient result unexpectedly saved")

        self.logging.info(TEST_STEP + "Remove strip then login again after auto-logout")
        self.remove_strip_and_close_door()
        self.do_login_user()

        qc_test_sequence_number = self.get_tsn_of_next_test()
        self.logging.info(TEST_STEP + "Run QC test")
        self.initiate_dry_qc_tst(qc_level=qc_level_1, qc_lot_number="1000000000000161")
        self.wait_for_serial_output(MODAL_ERROR_033_GUI, timeout=90, test_step=True)

        self.logging.info(TEST_STEP + "Wait for auto-logout to complete - QC test")
        self.wait_for_serial_output(LOGIN_SCREEN, timeout=AUTO_LOGOUT_TIME)

        self.logging.info(TEST_STEP + "Verify QC result was not saved")
        assert qc_test_sequence_number not in TestResultList().get_list_of_results(), (
                ASSERTION_ERROR + "QC result unexpectedly saved")

        self.log_complete()

    def test_auto_logout_severe_alert_no_autosave(self):
        self.log_start("V5P2-UIRSSYS-57 No result auto-saved after auto logout before sample application - severe alert")

        patient_test_sequence_number = self.get_tsn_of_next_test()
        self.logging.info(TEST_STEP + "Run patient test")
        self.initiate_dry_patient_tst(
            strip_lot=LCF_SEAL_LOT_NUMBER,
            lot_file=LCF_SEAL_ALERT_BEFORE_SAMPLE,
            test_type="fluvid_clinical",
            sample_type="nasal_swab")
        self.wait_for_serial_output(STRIP_NOT_SEALED_MODAL, timeout=90, test_step=True)

        self.logging.info(TEST_STEP + "Wait for auto-logout to complete - patient test")
        self.wait_for_serial_output(LOGIN_SCREEN, timeout=AUTO_LOGOUT_TIME)

        self.logging.info(TEST_STEP + "Verify patient test result was not saved")
        assert patient_test_sequence_number not in TestResultList().get_list_of_results(), (
                ASSERTION_ERROR + "Patient result unexpectedly saved")

        self.logging.info(TEST_STEP + "Dismiss alert, remove strip then login again after auto-logout")
        self.touch_ui_object(confirm_button_alert044, test_step=True)
        self.remove_strip_and_close_door()
        self.do_login_user()

        qc_test_sequence_number = self.get_tsn_of_next_test()
        self.logging.info(TEST_STEP + "Run QC test")
        self.initiate_dry_qc_tst(qc_level=qc_level_1, qc_lot_number="1000000000000051")
        self.wait_for_serial_output(STRIP_NOT_SEALED_MODAL, timeout=90, test_step=True)

        self.logging.info(TEST_STEP + "Wait for auto-logout to complete - QC test")
        self.wait_for_serial_output(LOGIN_SCREEN, timeout=AUTO_LOGOUT_TIME)

        strip_not_sealed_modal = self.wait_for_serial_output(STRIP_NOT_SEALED_MODAL, test_step=False)

        self.logging.info(TEST_STEP + "Verify QC result was not saved")
        assert qc_test_sequence_number not in TestResultList().get_list_of_results(), (
                ASSERTION_ERROR + "QC result unexpectedly saved")

        if strip_not_sealed_modal:
            self.touch_ui_object(confirm_button_alert044, test_step=True)  # dismiss alert so teardown can remove strip

        self.log_complete()
