from __future__ import absolute_import

from framework.application.application import settings_add_qc, settings_load

from framework.assay_general.TR_List import TestResultList
from framework.assay_general.constants import HOME_SCREEN_INDICATOR, DEFAULT_STRIP_NUMBER,  \
    CLOSE_DOOR_INDICATOR
from framework.config.ui_strings import UI_STRINGS
from framework.page_objects.alerts.alert004_qc_override_comment import override_reason_confirm_button_alert004
from framework.page_objects.alerts.alert029_qc_override import override_button_alert029
from framework.page_objects.errors.error016_test_timeout import ok_button_error016
from framework.test.base_constants import TEST_STEP, ASSERTION_ERROR
from tests_qc_policy.qc_policy_constants import QC_MANAGEMENT, QC_BASIS, MANAGEMENT_BY_TYPE, BASIS_MANDATORY_OVERRIDE
from tests_qc_policy.qc_policy_utils import QCPolicyManagementUtil

EXPECTED_OVERRIDE_COMMENT = "Show"

class TestQCOverrideComment(QCPolicyManagementUtil):
    """
    Jama V5P2-SSYSVRF-7503
    Test that if a long QC override comment is entered before performing a patient test, that it is discarded and does
    not appear in the QC override comment field of the following patient test.
    """

    def _initiate_patient_test_override(self, lot_number, assay, sample_type):
        self.override_strip_barcode(lot_number, DEFAULT_STRIP_NUMBER)
        self._select_patient_test_from_home_screen()
        self.touch_ui_object(self.po.shared_objects.next_button)
        self._confirm_patient_no_details()
        self._open_door_and_insert_strip(scan_lot_file=True)
        self._select_sample_type(assay=assay, sample_type=sample_type)
        self.touch_ui_object(override_button_alert029)

    def test_qc_override_comment(self):
        self.log_start("Test QC override comment for patient test is discarded if test is not completed")

        self.logging.info("*** Precondition: set QC policy to mandatory with override, by type")
        self._wait_for_helper(settings_add_qc(QC_MANAGEMENT, MANAGEMENT_BY_TYPE))
        self._wait_for_helper(settings_load())
        self._wait_for_helper(settings_add_qc(QC_BASIS, BASIS_MANDATORY_OVERRIDE))
        self._wait_for_helper(settings_load())

        # NT-pro master LCF with modified script that will progress quickly to the sample application timeout.
        assert self.overwrite_and_program_new_lot_file(
            lct_file_path="SW_wet_lct/6001095_quick_sample_apply_timeout.lct")

        self.do_login_admin()
        self.logging.info(TEST_STEP + "Initiate first patient test")
        self._initiate_patient_test_override(lot_number="6001095", assay="ntprobnp", sample_type="capillary")

        self.logging.info(TEST_STEP + "Enter full length QC override comment")
        self.text_entry("Abcdefghij1234567890", start_upper=True)
        self.touch_ui_object(override_reason_confirm_button_alert004)

        self.logging.info(TEST_STEP + "Don't apply a sample in time, then dismiss timeout error and return home")
        self.wait_for_serial_output(UI_STRINGS.MODAL_ERROR_016_GUI, test_step=True, timeout=20)
        self.touch_ui_object(ok_button_error016)
        self.remove_strip_and_close_door()
        self.wait_for_serial_output(HOME_SCREEN_INDICATOR)

        assert self.overwrite_and_program_new_lot_file(
            lct_file_path="dry_lcf_lct/Dry_CRP_v11_Plasma35o0_QCPass_NoBiasCheck.lct")

        self.logging.info(TEST_STEP + "Initiate second patient test")
        self._initiate_patient_test_override(lot_number="1234567", assay="crp", sample_type="plasma")

        self.logging.info(TEST_STEP + "Enter short QC override comment")
        self.text_entry(EXPECTED_OVERRIDE_COMMENT, start_upper=True)
        self.touch_ui_object(override_reason_confirm_button_alert004)

        self.logging.info(TEST_STEP + "Perform patient test, accept the result and return home")
        self.wait_for_serial_output(CLOSE_DOOR_INDICATOR, test_step=True)
        self._close_the_door()
        self.complete_to_end()

        self.logging.info(TEST_STEP + "Verify only 1 result")
        tr_list = TestResultList()
        assert len(tr_list.get_list_of_results()) == 1, ASSERTION_ERROR + "Result unexpectedly saved for error test"

        self.logging.info(TEST_STEP + "Verify override comment is the one we entered for the second patient test")
        valid_result = tr_list.get_last_result()
        assert valid_result.qc_override_comment_text == EXPECTED_OVERRIDE_COMMENT, \
            ASSERTION_ERROR + "Override comment may not have been discarded, expected comment {} but got {}".format(
                EXPECTED_OVERRIDE_COMMENT, valid_result.qc_override_comment_text)

        self.logging.info(TEST_STEP + "Verify standard comment is blank, override comment not displayed there")
        assert valid_result.free_form_comment_text == "", \
            ASSERTION_ERROR + "Expected test result comment to be blank, but its {}".format(
                valid_result.free_form_comment_text)

        self.log_complete()
