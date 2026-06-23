from __future__ import absolute_import

from framework.assay_general.base_test_general import BaseTestGeneral
from framework.assay_general.constants import DEFAULT_STRIP_NUMBER
from framework.config.ui_strings import UI_STRINGS
from framework.test.base_constants import ASSERTION_ERROR, TEST_STEP

LOT_FILE = "dry_lcf_lct/V13-DRY-HbA1c-inRange-UoM_1000005.lct"
LOT_NUMBER = "1000005"
class TestError119(BaseTestGeneral):
    """ Jama V5P2-SSYSVRF-15701. Test we see error 119 if the test start parameters are corrupted"""

    def test_start_params_corrupted(self):
        self.log_start("Error is displayed if test start params are corrupted")

        assert self.overwrite_and_program_new_lot_file(lct_file_path=LOT_FILE)
        self.override_strip_barcode(LOT_NUMBER, DEFAULT_STRIP_NUMBER)

        self.do_login_admin()
        self.logging.info(TEST_STEP + "Initiate patient test")
        self._select_patient_test_from_home_screen()
        self.touch_ui_object(self.po.shared_objects.next_button)
        self._confirm_patient_no_details()
        self._open_door_and_insert_strip(scan_lot_file=True)
        self._select_sample_type(assay="hba1c", sample_type="capillary")
        self._wait_for_add_sample_indication(clear_timestamps=True)
        self._add_sample()
        self._close_the_door()

        self.logging.info(TEST_STEP + "Corrupt start parameters")
        assert self.wait_for_serial_output(UI_STRINGS.ERROR_119_TEXT, timeout=15, test_step=True,
                                           wrapped_command="TR STARTPARAMSCORRUPT"), ASSERTION_ERROR + "Error 119 not shown"

        self.touch_ui_object(self.po.errors.ok_button_error119)
        self._open_the_door()
        self.remove_strip_and_close_door()
        self.logging.info(TEST_STEP + "Check result wasn't saved")
        assert not self.get_result_files(), ASSERTION_ERROR + "Result file unexpectedly saved"

        self.log_complete()
