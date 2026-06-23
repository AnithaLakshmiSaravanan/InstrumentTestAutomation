from framework.assay_general.TR_List import TestResultList
from framework.assay_general.base_test_general import BaseTestGeneral
from framework.assay_general.constants import MODAL_ERROR_005_GUI, HEATER_COMMAND_ACCEPTED, \
    HEATER_STABLE_MESSAGE, ANIM_MIN_WAIT, INSERT_STRIP_SCREEN
from framework.test.base_constants import OK_STATUS, ASSERTION_ERROR, TEST_STEP, TestType

# Lot file does a HTR 1 to 30C very early in the script to trigger error 005
LOTFILE_ERROR_005 = "framework/nfc/tag_files/tag_binaries/dry_lcfs/error_005_30C.lct"

class TestHeaterError005(BaseTestGeneral):

    @classmethod
    def setup_class(cls, **kwargs):
        super(TestHeaterError005, cls).setup_class(nfc_tag=LOTFILE_ERROR_005, **kwargs)

    def test_heater_error_005(self):
        self.log_start("Generate error 005 and confirm result not saved")

        self.logging.info(TEST_STEP + "Pre-install lot to reduce time between preheat and test run")

        self.do_login_admin()
        self.settings_install_lcf(do_login=False)

        self.logging.info(TEST_STEP + "Preheat heater to 55C")

        self.wait_for_serial_output(HEATER_COMMAND_ACCEPTED,
                                    wrapped_command="INS HTR 1",
                                    test_step=True)
        self.wait_for_serial_output(OK_STATUS,
                                    wrapped_command="INS HTR_RAMP 55 10",
                                    test_step=True)
        self.wait_for_serial_output(HEATER_STABLE_MESSAGE,
                                    timeout=200,
                                    test_step=True)

        self.logging.info(TEST_STEP + "Start patient test")

        self.override_strip_barcode(5000634)
        patient_test_sequence_number = self.get_tsn_of_next_test()
        # As error occurs before FILL, we need to go through specific steps of workflow
        self._select_patient_test_from_home_screen()
        self._add_patient_details()
        self._open_door_and_insert_strip(scan_lot_file=False)
        self._select_sample_type(assay="generic1", sample_type="only")
        self.wait_for_serial_output(MODAL_ERROR_005_GUI, test_step=True)

        # Check we can clear dialog
        self.sleep(ANIM_MIN_WAIT)
        self.touch_ui_object(self.po.errors.ok_button_error005, wait_for=INSERT_STRIP_SCREEN, test_step=True)

        self.remove_strip_and_close_door()
        self._wait_for_home_screen()

        self.logging.info(TEST_STEP + "Verify patient test result was not saved")
        assert patient_test_sequence_number not in TestResultList().get_list_of_results(), (
                ASSERTION_ERROR + "Patient result unexpectedly saved")

        self.logging.info(TEST_STEP + "Start QC test")

        qc_test_sequence_number = self.get_tsn_of_next_test()
        self._select_qc_test_from_home_screen()
        self._open_door_and_insert_strip(scan_lot_file=False)
        self._select_qc_level_and_qc_lot_number(qc_level=self.po.quality_control.qc_level_1,
                                                lot_number=self.qc_scheme_1_code(TestType.CRP, 1))
        self.wait_for_serial_output(MODAL_ERROR_005_GUI, test_step=True, timeout=30)

        # Check we can clear dialog
        self.sleep(ANIM_MIN_WAIT)
        self.touch_ui_object(self.po.errors.ok_button_error005, wait_for=INSERT_STRIP_SCREEN, test_step=True)

        self.remove_strip_and_close_door()
        self._wait_for_home_screen()

        self.logging.info(TEST_STEP + "Verify QC test result was not saved")
        assert qc_test_sequence_number not in TestResultList().get_list_of_results(), (
                ASSERTION_ERROR + "QC result unexpectedly saved")


        self.log_complete()
