from __future__ import absolute_import

from framework.assay_general.base_test_general import BaseTestGeneral
from framework.assay_general.constants import HOME_SCREEN_INDICATOR, OK_STATUS, TEST_MANAGEMENT_GUI, SETTINGS_SCREEN
from framework.config.ui_strings import UI_STRINGS
from framework.test.base_constants import TEST_STEP

ERROR_NAME_MAP = {
    106: "Invalid Lot Cal File",
    108: "Test Operation Error",
    109: "Invalid Lot Cal File",
    126: "Instrument Error",
    66: "Instrument Error",
    65: "Instrument Error",
    56: "Strip Lot Not Permitted",
    55: "Strip Lot Not Permitted",
    22: "Test Lot Not Permitted",
    26: "Test Strip Lot Expired",
    54: "Strip Lot Expired",
    53: "Strip Lot Expired",
    23: "Test Type Not Permitted",
}

# This will be False after POCBUG-2104 fixed
INSTRUMENT_DELETES_VALID_UNUSABLE_LOTS = True


class BaseTestLcf(BaseTestGeneral):
    """
    Base class for tests where we check the retention (or not) of loading an LCF (in error conditions)
    """
    WORKFLOW_ERROR_DISMISS_BUTTONS = {
        3: BaseTestGeneral.po.errors.ok_button_error003,
        22: BaseTestGeneral.po.errors.cancel_button_022_error,
        23: BaseTestGeneral.po.errors.cancel_button_023_error,
        26: BaseTestGeneral.po.errors.cancel_button_026_error,
        53: BaseTestGeneral.po.errors.cancel_button_053_error,
        54: BaseTestGeneral.po.errors.ok_button_error054,
        55: BaseTestGeneral.po.errors.cancel_button_055_error,
        56: BaseTestGeneral.po.errors.ok_button_error056,
        65: BaseTestGeneral.po.errors.ok_button_4line_error,
        66: BaseTestGeneral.po.errors.ok_button_error066,
        106: BaseTestGeneral.po.errors.ok_button_error106,
        108: BaseTestGeneral.po.errors.ok_button_error108,
        109: BaseTestGeneral.po.errors.cancel_button_109_error,
        126: BaseTestGeneral.po.errors.cancel_button_126_error,
    }

    SETTINGS_ERROR_DISMISS_BUTTONS = {
        3: BaseTestGeneral.po.errors.ok_button_error003,
        22: BaseTestGeneral.po.errors.cancel_button_022_error,
        23: BaseTestGeneral.po.errors.cancel_button_023_error,
        26: BaseTestGeneral.po.errors.cancel_button_026_error,
        53: BaseTestGeneral.po.errors.cancel_button_053_error,
        54: BaseTestGeneral.po.errors.ok_button_error054,
        55: BaseTestGeneral.po.errors.cancel_button_055_error,
        56: BaseTestGeneral.po.errors.ok_button_error056,
        65: BaseTestGeneral.po.errors.ok_button_4line_error,
        66: BaseTestGeneral.po.errors.ok_button_error066,
        106: BaseTestGeneral.po.errors.ok_button_error106,
        108: BaseTestGeneral.po.errors.ok_button_error108,
        109: BaseTestGeneral.po.errors.cancel_button_109_error,
        126: BaseTestGeneral.po.errors.ok_button_126_error,
    }

    def attempt_install_and_check_unusable_lot_file_via_settings(self,
                                                                 error_code,
                                                                 lot_file_no,
                                                                 lot_file_invalid,
                                                                 error_detail,
                                                                 error_sub_code=None,
                                                                 settings_applied=False,
                                                                 relaxed=False,
                                                                 error_check=None,
                                                                 ):
        """
        Assuming we start from Home Screen, try to install a new lot file via Settings but expect an error
        @param error_code: int: expected error code
        @param lot_file_no: str: lot file number (zero padded)
        @param lot_file_invalid: bool default True: True if lot file is completely invalid, False if unusable but valid
        @param error_sub_code: Optional str: expected error sub-code message
        @param error_detail: str: additional expected error message
        @param settings_applied: bool : have any settings files been applied to instrument, e.g. region
        @param relaxed: bool: if True, don't error out on missing subcode on settings install (default False)
        @param error_check: Optional dict: {"name": str, "payload": str}
        @return:
        """
        error_check = error_check or {}
        expected_error = self.get_expected_error_from_code(
            error_code,
            error_check,
        )
        self.logging.info("{} Attempt lot file install in Settings for strip {}".format(
            TEST_STEP, lot_file_no))

        log = self.settings_install_lcf_with_error(
            expected_error=expected_error,
            is_test_step=True,
            navigate=True,
            do_login=False,
            settings_applied=settings_applied
        )
        self.logging.info("Expected error {} seen".format(error_code))
        self.touch_ui_object(self.SETTINGS_ERROR_DISMISS_BUTTONS[error_code])
        self.touch_ui_object(self.po.shared_objects.back_button)
        self.wait_for_serial_output(TEST_MANAGEMENT_GUI, test_step=True)
        self.touch_ui_object(self.po.shared_objects.back_button)
        self.wait_for_serial_output(SETTINGS_SCREEN)
        self.touch_ui_object(self.po.shared_objects.home_button)
        self.wait_for_serial_output(HOME_SCREEN_INDICATOR)
        self.logging.info(TEST_STEP + "Returned to home screen")

        if error_sub_code and not relaxed:
            assert error_sub_code in log, "Did not get Error {} detail in log".format(error_sub_code)
        assert error_detail in log, "Did not get error detail {} in log".format(error_detail)

        # Verify the LCF storage status
        self.check_lot_file_presence(lot_file_no,
                                     should_be_deleted=lot_file_invalid or INSTRUMENT_DELETES_VALID_UNUSABLE_LOTS)

    def attempt_load_and_check_unusable_lot_file_via_workflow(self,
                                                              lot_file_no,
                                                              error_code,
                                                              error_detail,
                                                              expected_sub_code=None,
                                                              install=True,
                                                              qc=False,
                                                              lot_file_invalid=True,
                                                              relaxed=False,
                                                              timeout=10,
                                                              error_check=None):
        """
        Assuming we start from Home Screen, for patient or QC test, try to use a lot file but expect an error
        @param lot_file_no: str: lot file number (zero padded)
        @param error_code: int: expected error code
        @param expected_sub_code: Optional str: expected error sub-code message
        @param error_detail: str: additional expected error message
        @param install: bool default True: True if we expect to install lot file from NFC, False if already installed
        @param qc: bool default False: True to run QC workflow, False to run Patient workflow
        @param lot_file_invalid: bool default True: True if lot file is completely invalid, False if unusable but valid
        @param relaxed: bool: if True, don't error out on missing subcode on settings install, default False
        @param error_check: Optional dict: {"name": str, "payload": str}
        @return: None
        """
        qc_map = {True: "QC", False: "Patient"}
        self.logging.info("{} Attempt lot file load in {} workflow for strip {}".format(
            TEST_STEP, qc_map[qc], lot_file_no))
        self.override_strip_barcode(lot_number=lot_file_no)
        error_check = error_check or {}
        expected_error = self.get_expected_error_from_code(
            error_code,
            error_check,
        )
        if qc:
            self._select_qc_test_from_home_screen()
        else:  # Patient Test
            self._select_patient_test_from_home_screen()
            self._add_patient_details()

        self._wait_for_insert_strip_screen()
        self._open_the_door()
        if install:
            self._insert_a_strip(UI_STRINGS.ADD_LOT_MODAL)
            self.touch_ui_object(self.po.popups.manual_install_button)
        else:
            self._insert_a_strip("XMSG_STRIP_DETECTED")

        log = self.wait_for_serial_output(expected_error, test_step=True, timeout=timeout,
                                          error_condition=UI_STRINGS.SELECT_SAMPLE_TYPE_SCREEN)
        self.logging.info(TEST_STEP + "Expected error {} seen".format(error_code))
        # Now, depending on the error, pressing OK would either take us back to scan again or to home screen.
        # However, if we remove the strip then we get a new error (003) that will generally go back to Home
        # when cleared by pressing OK
        self.remove_strip_and_close_door()
        got_error_003 = self.wait_for_serial_output(UI_STRINGS.MODAL_ERROR_003_GUI)
        if got_error_003:
            self.logging.info("Clearing Error 003")
            # Clear error and return home
            self.touch_ui_object(self.WORKFLOW_ERROR_DISMISS_BUTTONS[3])
            self.wait_for_serial_output(HOME_SCREEN_INDICATOR, test_step=True)
        else:
            # If we don't get error 003 then we must be on an error that is "insert a valid strip"
            self.logging.info(f"Attempt to dismiss error {error_code} if it is still there")
            self.touch_ui_object(self.WORKFLOW_ERROR_DISMISS_BUTTONS[error_code])
            self.logging.info("Cancelling test")
            self._cancel_running_test(HOME_SCREEN_INDICATOR)
        self.logging.info(TEST_STEP + "Returned to home screen")

        if expected_sub_code and not relaxed:
            self.logging.info(TEST_STEP + "Check for {}".format(expected_sub_code))
            assert expected_sub_code in log, "Did not get Error {} detail in log".format(expected_sub_code)
        assert error_detail in log, "Did not get error detail {} in log".format(error_detail)
        # Verify the LCF storage status
        self.check_lot_file_presence(lot_file_no,
                                     should_be_deleted=lot_file_invalid or INSTRUMENT_DELETES_VALID_UNUSABLE_LOTS)

    @staticmethod
    def get_expected_error_from_code(error_code, error_check=None):
        """
        Given a lot file error code, determine the associated error message
        @param error_code: int: expected error code
        @param error_check: Optional dict with keys name and payload.
                           name/payload must be provided together, or both
                           omitted.
        @return: str: expected error message
        """
        error_check = error_check or {}
        error_message_name = error_check.get("name")
        error_message_payload = error_check.get("payload")

        expected = "SOURCE:GUI,ID:{}".format(error_code)

        has_name = error_message_name is not None
        has_payload = error_message_payload is not None
        assert has_name == has_payload, (
             'Provide both error_check["name"] and error_check["payload"],'
             'or provide neither.'
        )

        if has_name:
            payload_str = str(error_message_payload)
            expected = f"{expected},NAME:{error_message_name}"
            expected = f"{expected}, PAYLOAD:{{{payload_str}}}"
        return expected

    def install_load_and_check_invalid_lot_file(self, lot_file_no, lct_file,
                                                error_code_settings,
                                                error_code_workflow,
                                                error_sub_code, error_detail,
                                                delete_lot=False):
        """
        On lot files that are invalid, Instrument will always delete lot file after install attempt
        1. Try via settings
        2. Try via Patient test
        3. Try via adhoc QC
        Assumes on admin Home screen, logged in
        @param lot_file_no: str: lot file number as appears in lot file directory
        @param lct_file: str: path to lot file to load
        @param error_code_settings: int: error code that this file gives on Settings install
        @param error_code_workflow: int: error code that this file gives on test workflow install
        @param error_sub_code: int|str: error sub code or message
        @param error_detail: str: additional error string to check for
        @param delete_lot: bool: delete lot after each install
        @return: None
        """
        settings_applied = self.are_network_settings_present()
        if isinstance(error_sub_code, int):
            error_sub_code = "err={}".format(error_sub_code)
        assert self.overwrite_and_program_new_lot_file(lct_file_path=lct_file), 'Error programming new tag.'
        self.logging.info("Attempt install LCF via settings")
        self.attempt_install_and_check_unusable_lot_file_via_settings(
            error_code=error_code_settings,
            lot_file_no=lot_file_no,
            error_sub_code=error_sub_code,
            error_detail=error_detail,
            lot_file_invalid=True,
            settings_applied=settings_applied
        )
        if delete_lot:
            self.delete_lot(lot_file_no)
        self.logging.info("Attempt install LCF via PT")
        self.attempt_load_and_check_unusable_lot_file_via_workflow(
            lot_file_no=lot_file_no,
            error_code=error_code_workflow,
            expected_sub_code=error_sub_code,
            error_detail=error_detail,
            install=True,
            qc=False,
            lot_file_invalid=True,
        )
        if delete_lot:
            self.delete_lot(lot_file_no)
        self.logging.info("Attempt install LCF via QC")
        self.attempt_load_and_check_unusable_lot_file_via_workflow(
            lot_file_no=lot_file_no,
            error_code=error_code_workflow,
            expected_sub_code=error_sub_code,
            error_detail=error_detail,
            install=True,
            qc=True,
            lot_file_invalid=True,
        )
        if delete_lot:
            self.delete_lot(lot_file_no)

    def install_load_and_check_unusable_lot_file(self,
                                                 lot_file_no,
                                                 lct_file,
                                                 error_sub_code,
                                                 error_detail,
                                                 error_code_settings,
                                                 error_code_workflow,
                                                 set_unusable_state,
                                                 error_code_load=None,
                                                 error_sub_code_workflow=None,
                                                 relaxed=False,
                                                 settings_error_check=None,
                                                 workflow_error_check=None,
                                                 load_error_check=None,
                                                 ):
        """
        On lot files that are unusable rather than invalid, lot file may not be deleted
        For testing this depends on setting INSTRUMENT_DELETES_VALID_UNUSABLE_LOTS
        Assumes on admin Home screen, logged in. If
        1. Install while valid
        2. Set invalid state
        3. Use while invalid, file stays*
        4. Reset/Remove file manually if required
        5. Install while invalid (each of settings/pt/qc)
        6. Reset/Remove file manually after each of step #6 if required
        @param lot_file_no: str: lot file number as appears in lot file directory
        @param lct_file: str: path to lot file to load
        @param error_code_settings: int: error code that this file gives on Settings install
        @param error_code_workflow: int: error code that this file gives on test workflow install
        @param error_code_load: Optional int: error code on test workflow load (default same as workflow)
        @param error_sub_code: int|str: error sub code or message
        @param error_sub_code_workflow: Optional int|str: different error sub code for workflow (default same as others)
        @param error_detail: str: additional error string to check for
        @param set_unusable_state: function: function to call to set the state to  make this lot file unusable
                                             if this changes settings, make sure some settings are applied before call
        @param relaxed: bool: if True, don't error out on missing subcode on settings install, default False
        @param settings_error_check: Optional dict: {"name": str, "payload": str}
        @param workflow_error_check: Optional dict: {"name": str, "payload": str}
        @param load_error_check: Optional dict: {"name": str, "payload": str}
        @return: None
        """
        settings_present = self.are_network_settings_present()
        if isinstance(error_sub_code, int):
            error_sub_code = "err={}".format(error_sub_code)
        if not error_code_load:
            error_code_load = error_code_workflow
            load_error_check = workflow_error_check
        if not error_sub_code_workflow:
            error_sub_code_workflow = error_sub_code
        elif isinstance(error_sub_code_workflow, int):
            error_sub_code_workflow = "err={}".format(error_sub_code_workflow)
        self.logging.info(TEST_STEP + "Load lot file via settings menu")
        assert self.overwrite_and_program_new_lot_file(lct_file_path=lct_file), 'Error programming new tag.'
        self.settings_install_lcf(assay_first_load=False, do_login=False, settings_applied=settings_present)
        set_unusable_state()
        self.attempt_load_and_check_unusable_lot_file_via_workflow(
            lot_file_no=lot_file_no,
            error_code=error_code_load,
            expected_sub_code=error_sub_code,
            error_detail=error_detail,
            install=False,
            qc=False,
            lot_file_invalid=False,
            error_check=load_error_check,
        )
        if not INSTRUMENT_DELETES_VALID_UNUSABLE_LOTS:
            self.delete_lot(lot_file_no)
        self.attempt_install_and_check_unusable_lot_file_via_settings(
            error_code=error_code_settings,
            lot_file_no=lot_file_no,
            error_sub_code=error_sub_code,
            error_detail=error_detail,
            lot_file_invalid=False,
            settings_applied=settings_present,
            relaxed=relaxed,
            error_check=settings_error_check,
        )
        if not INSTRUMENT_DELETES_VALID_UNUSABLE_LOTS:
            self.delete_lot(lot_file_no)
        self.attempt_load_and_check_unusable_lot_file_via_workflow(
            lot_file_no=lot_file_no,
            error_code=error_code_workflow,
            expected_sub_code=error_sub_code_workflow,
            error_detail=error_detail,
            install=True,
            qc=False,
            lot_file_invalid=False,
            relaxed=True,
            error_check=workflow_error_check,
        )
        if not INSTRUMENT_DELETES_VALID_UNUSABLE_LOTS:
            self.delete_lot(lot_file_no)
        self.attempt_load_and_check_unusable_lot_file_via_workflow(
            lot_file_no=lot_file_no,
            error_code=error_code_workflow,
            expected_sub_code=error_sub_code_workflow,
            error_detail=error_detail,
            install=True,
            qc=True,
            lot_file_invalid=False,
            relaxed=True,
            error_check=workflow_error_check,
        )

    def delete_lot(self, lot_file_no):
        """
        Delete lot file and script from Instrument
        @param lot_file_no: str: lot file number, as a zero-padded string as it appear in lot dir
        @return: None
        """
        self.wait_for_serial_output(OK_STATUS, wrapped_command="FILE DEL lot/{}.lcf".format(lot_file_no))
        self.wait_for_serial_output(OK_STATUS, wrapped_command="FILE DEL lot/{}.lsc".format(lot_file_no))

    def are_network_settings_present(self):
        """
        Determine if any network settings have been applied, settings dump says Default or Network
        @return: boolean
        """
        log = self.wait_for_serial_output(OK_STATUS, wrapped_command="SETTINGS DUMP")
        settings_applied = "Settings Source: Network" in log
        self.logging.info("*** Settings Applied: {}".format(settings_applied))
        return settings_applied
