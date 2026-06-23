# Generate close-door-too-early error
# Generate open door during processing error
# Cancel test
# Do not close door in time
# Check for each of those 4 recorded in audit log
from __future__ import absolute_import
from framework.assay_general.constants import INSERT_STRIP_SCREEN
from framework.config.ui_strings import UI_STRINGS
from framework.immuno.base_test_immuno import BaseTestImmuno
from framework.page_objects.errors import ok_button_error002
from framework.page_objects.errors.error016_test_timeout import ok_button_error016
from framework.page_objects.errors.error108_test_operation import ok_button_error108
from framework.test.base_constants import TEST_START, TEST_COMPLETE


class TestAuditLogPtErrors(BaseTestImmuno):

    def setup(self):
        self.lot_file_scanned = False

    def execute_dry_run_with_error(self, error_type):
        """
        Run a dry lot file and induce one of four errors/events
        @param error_type: str: (early door|timeout|open door|cancel)
        @return: None
        """
        self._select_patient_test_from_home_screen()
        self._add_patient_details(None, None, None)
        self._open_door_and_insert_strip(scan_lot_file=not self.lot_file_scanned)
        self.lot_file_scanned = True
        self._select_sample_type(assay="CRP", sample_type="PLASMA")
        if error_type == "early door":
            self._close_the_door("ERROR_ERRMON_DOOR_CLOSED", test_step=True)
            self.wait_for_serial_output(UI_STRINGS.ERROR_TEST_OPERATION_GUI, test_step=True)
            self.touch_ui_object(ok_button_error108, wait_for=INSERT_STRIP_SCREEN)
            self.complete_to_end(wait_for_test_screen=False, finish_from_test_result=False,)
            return
        self._wait_for_add_sample_indication()
        if error_type == "timeout":
            self.wait_for_serial_output(UI_STRINGS.MODAL_ERROR_016_GUI,
                                        timeout=60,
                                        test_step=True)
            self.touch_ui_object(ok_button_error016)
            self.complete_to_end(open_the_door=False)
            return
        self._add_sample()
        self._close_the_door()
        self.wait_for_serial_output("SCRN_TST_PROCG1",
                                    test_step=True)
        if error_type == "open door":
            self._open_the_door(wait_for=UI_STRINGS.MODAL_ERROR_002_GUI)
            self.touch_ui_object(ok_button_error002)
            self.complete_to_end(open_the_door=False)
            return
        elif error_type == "cancel":
            self.touch_ui_object(self.po.test_process.cancel_button_insert_strip)
            self.touch_ui_object(self.po.test_process.cancel_test_progress_yes)
            self.complete_to_end()
            return

    def test_audit_log_patient_errors(self):
        title = "Confirm audit log entries for patient test errors"
        self.logging.info(TEST_START + title)

        assert self.overwrite_and_program_new_lot_file(
            file1="dry_lcfs/successive_loops_file1.bin",
            file0="uom_error_case_binaries/file0.bin"
        ), 'Error programming new tag.'

        self.do_login_admin()

        errors_to_test = {
            "early door": "ERROR_ERRMON_DOOR_CLOSED | Test error code: 3502",
            "timeout": "ERROR_DXRUNNER_DCLOSE_TIMEOUT | Test error code: 3600",
            "open door": "ERROR_ERRMON_DOOR_OPEN | Test error code: 3501",
            "cancel": "ERROR_DXRUNNER_CANCELLED_BY_USER | Test error code: 3609",
        }

        auditlog_checks = []
        boilerplate = "did not find audit log entry for "
        for error_type in sorted(errors_to_test.keys()):
            self.logging.info("Generating {} patient test error".format(error_type))
            tsn = self.get_tsn_of_next_test()
            self.execute_dry_run_with_error(error_type=error_type)
            audit_msg = errors_to_test[error_type]
            auditlog_checks.append((audit_msg, boilerplate + error_type))
            if error_type != "early door":
                # Each test generates a test record except the "early door" one, check they are sent to wireless module
                auditlog_checks.append(("Successfully sent the test record: {} to network module to upload".format(tsn),
                                        "{} test record upload {}".format(boilerplate, tsn)))

        self.auditlog_checklist(reversed(auditlog_checks), ordered=True)
        self.logging.info(TEST_COMPLETE + title)
