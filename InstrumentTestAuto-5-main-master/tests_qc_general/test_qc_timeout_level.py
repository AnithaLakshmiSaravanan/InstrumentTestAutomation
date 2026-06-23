from __future__ import absolute_import
from framework.assay_general.base_test_general import BaseTestGeneral
from framework.config.ui_strings import UI_STRINGS
from framework.page_objects.quality_control import qc_level_2
from framework.test.base_constants import TEST_START, TEST_COMPLETE


class TestQCTimeoutLevel(BaseTestGeneral):

    def do_paused_qc(self):
        assert self.overwrite_and_program_new_lot_file(lct_file_path="dry_lcfs/dry_crp_one_sample_type.lct"), \
            'Error programming new tag.'
        self.do_login_user()
        self._select_qc_test_from_home_screen()
        self._open_door_and_insert_strip(scan_lot_file=True)
        # Now we get the QC level screen
        self.wait_for_serial_output(UI_STRINGS.CONFIRM_TST_TYPE, test_step=True)
        self.touch_ui_object(self.po.popups.confirm_button)

    def test_qc_timeout_level(self):
        title = "Timeout waiting for level selection on QC test gives error 016-3525"
        self.logging.info(TEST_START + title)

        qc_lot_number = "1000000001000042"

        # Get to QC level screen
        self.do_paused_qc()
        # Wait 15 mins
        self.sleep(15 * 60)
        # Wake up screen
        self.touch_ui_object(self.po.shared_objects.status_bar)
        self.sleep(1)
        self.touch_ui_object(qc_level_2)
        self.sleep(1)
        self.text_entry(qc_lot_number)
        self.touch_ui_object(self.po.shared_objects.next_button)
        self.wait_for_serial_output("ERROR_ERRMON_STRIP_OPEN_TIMEOUT", test_step=True)

        self.logging.info(TEST_COMPLETE + title)
