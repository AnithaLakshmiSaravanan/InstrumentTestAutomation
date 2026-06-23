"""
Set date before software build, ignore the errors, and try and run a temporal correction lcf, expect an error and abort.

"""
from __future__ import absolute_import

from datetime import datetime

from framework.assay_general.constants import HOME_SCREEN_INDICATOR, PATIENT_DETAIL_SCREEN
from framework.config.ui_strings import UI_STRINGS
from framework.config.ui_version import UI_OLD, UIVersion
from framework.test.base_constants import TEST_START, TEST_COMPLETE, TEST_STEP, ANIM_MIN_WAIT
from tests_file_system.base_test_lcf import BaseTestLcf

PROCESSING_ERROR = "ERROR: ERROR_LOTFILE_INSTRUMENT_DATE_INVALID [2251]"

class TestTemporalBeforeBuild(BaseTestLcf):

    def teardown(self):
        # Restore real time
        self.set_instrument_time(datetime.now())

    def wait_for_error_067_and_dismiss(self):
        self.wait_for_serial_output(UI_STRINGS.INSTRUMENT_DATE_ERROR)
        self.sleep(ANIM_MIN_WAIT)
        self.touch_ui_object(self.po.home_screen.home_screen_date_error_dismiss)
        self.wait_for_serial_output(HOME_SCREEN_INDICATOR)

    def select_patient_test_with_error_67(self):
        if UIVersion.ui_version == UI_OLD:
            self.touch_ui_object(self.po.home_screen.patient_test_button, wait_for=PATIENT_DETAIL_SCREEN)
            self.wait_for_serial_output(UI_STRINGS.INSTRUMENT_DATE_ERROR)
            self.touch_ui_object(self.po.home_screen.home_screen_date_error_dismiss)
        else:
            # New UI shows Error 67 before changing screens, which is maybe more like logic flow suggests
            self.touch_ui_object(self.po.home_screen.patient_test_button)
            self.wait_for_serial_output(UI_STRINGS.INSTRUMENT_DATE_ERROR, test_step=True)
            self.touch_ui_object(self.po.home_screen.home_screen_date_error_dismiss, wait_for=PATIENT_DETAIL_SCREEN)

    def test_temporal_before_build(self):
        title = "Get an error if running temporal Patient test with invalid instrument date"
        self.logging.info(TEST_START + title)

        # Set date before instrument build. Date checking introduced in 2024.
        self.set_instrument_time(datetime(2024, 1, 1))
        assert self.overwrite_and_program_new_lot_file(lct_file_path="temporal/long_validity.lct")

        self.do_login_admin()
        self.wait_for_error_067_and_dismiss()

        self.logging.info(TEST_STEP + "Incorrect time and install lot file on patient workflow")
        self.select_patient_test_with_error_67()

        self._add_patient_details(None, None, None)
        self._wait_for_insert_strip_screen()
        self._open_the_door()
        self._insert_a_strip(UI_STRINGS.ADD_LOT_MODAL)
        self.touch_ui_object(self.po.popups.manual_install_button)
        self.wait_for_serial_output(PROCESSING_ERROR, test_step=True, timeout=30)

        self.wait_for_serial_output(UI_STRINGS.INSTRUMENT_DATE_ERROR)
        self.touch_ui_object(self.po.errors.dismiss_button_067_error)

        self.remove_strip_and_close_door()

        self.wait_for_error_067_and_dismiss()
        # At this point, LCF is installed and we're on home

        self.logging.info(TEST_STEP + "Incorrect time and load existing lot file")

        self.select_patient_test_with_error_67()

        self._add_patient_details(None, None, None)
        self._wait_for_insert_strip_screen()
        self._open_the_door()

        self._insert_a_strip(UI_STRINGS.INSTRUMENT_DATE_ERROR)
        self.touch_ui_object(self.po.errors.dismiss_button_067_error)

        self.remove_strip_and_close_door()

        self.wait_for_error_067_and_dismiss()

        # Remove lot so we can try on Settings
        self.delete_lot(1000243)

        self.logging.info(TEST_STEP + "Incorrect time and install lot file via Settings")

        # Tag is already written with the lot file, so can go straight to install it again
        self.settings_install_lcf_with_error(
            navigate=True,
            is_test_step=True,
            do_login=False,
            expected_error=PROCESSING_ERROR,
        )

        self.logging.info(TEST_COMPLETE + title)
