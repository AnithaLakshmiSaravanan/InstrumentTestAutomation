from __future__ import absolute_import
from framework.application.application import (
    settings_add_qc, settings_load
)
from framework.assay_general.constants import HOME_SCREEN_INDICATOR, TEST_RESULT_SCREEN, \
    QC_SELECTION_SCREEN, SCRIPT_RUNNER_ERROR
from framework.config.ui_strings import UI_STRINGS
from framework.page_objects.errors import ok_button_error002
from framework.test.base_constants import TEST_STEP, TEST_START, TEST_COMPLETE
from tests_qc_policy.qc_policy_constants import (
    QC_MANAGEMENT, QC_REQUIRE_AFTER_NEW_LOT
)
from tests_qc_policy.qc_policy_utils import QCPolicyManagementUtil


class TestQCPolicyByType(QCPolicyManagementUtil):

    def create_failed_qc_by_opening_door(self):
        self._open_the_door(wait_for_a_response=False)

    def handle_door_open_alert_and_return_to_home(self):
        self.wait_for_serial_output(UI_STRINGS.MODAL_ERROR_002_GUI, test_step=True)
        # Error 002-3501 has three lines of text (in English)
        self.touch_ui_object(ok_button_error002)
        # Get to result screen
        self.wait_for_serial_output(TEST_RESULT_SCREEN, test_step=True)
        # Save result
        self.touch_ui_object(self.po.shared_objects.finish_button)
        self.remove_strip_and_close_door()
        self.wait_for_serial_output(QC_SELECTION_SCREEN, test_step=True)
        self.touch_ui_object(self.po.shared_objects.home_button)
        self.wait_for_serial_output(HOME_SCREEN_INDICATOR, test_step=True)

    def handle_expired_qc_and_return_to_home(self):
        self.touch_ui_object(self.po.popups.cancel_qc_expired_mandatory)
        self.remove_strip_and_close_door()
        self.wait_for_serial_output(HOME_SCREEN_INDICATOR, test_step=True)

    def test_qc_policy_by_type(self):
        title = "Check QC policy behaviour By Type !! If test fails report in POCBUG-2241 !!"
        self.logging.info(TEST_START + title)
        self.settings_add_default()
        self._wait_for_helper(settings_add_qc(QC_MANAGEMENT, 0))
        self._wait_for_helper(settings_load())

        self.logging.info(TEST_STEP + "#1/2 Do QCs for lot 1")
        self.override_strip_barcode(1)
        self.execute_dry_lcf(
            log_in=True,
            error_condition=SCRIPT_RUNNER_ERROR,
            lot_file="dry_lcfs/same_limits_1.lct",
            scan_lot_file=True,
            qc_lot_number="1001-0000-0000-0051",
            qc_level=self.po.quality_control.qc_level_1,
            qc_policy_enabled=True
        )

        self.execute_dry_lcf(
            log_in=False,
            error_condition=SCRIPT_RUNNER_ERROR,
            scan_lot_file=False,
            qc_lot_number="1002-0000-0000-0052",
            qc_level=self.po.quality_control.qc_level_2,
            qc_policy_enabled=True
        )

        self.logging.info(TEST_STEP + "#3 Pass PT for lot 1")
        self.execute_dry_lcf(
            log_in=False,
            error_condition=SCRIPT_RUNNER_ERROR,
            scan_lot_file=False,
            sample_type="capillary",
            assay="hba1c"
        )

        self.logging.info(TEST_STEP + "#4 Fail lot 2 PT as needs QC")
        self.override_strip_barcode(2)
        log = self.execute_dry_lcf(
            log_in=False,
            error_condition=SCRIPT_RUNNER_ERROR,
            lot_file="dry_lcfs/same_limits_2.lct",
            scan_lot_file=True,
            sample_type="capillary",
            assay="hba1c",
            expect_expired=True
        )
        assert UI_STRINGS.QC_EXPIRED in log, "Did not get QC warning on new lot"
        self.handle_expired_qc_and_return_to_home()

        self.logging.info(TEST_STEP + "#5 Do QCs for lot 2")
        self.execute_dry_lcf(
            log_in=False,
            error_condition=SCRIPT_RUNNER_ERROR,
            qc_lot_number="1003-0000-0000-0051",
            scan_lot_file=False,
            qc_level=self.po.quality_control.qc_level_1,
            qc_policy_enabled=True
        )

        self.logging.info(TEST_STEP + "#6 Do QCs for lot 2")
        self.execute_dry_lcf(
            log_in=False,
            error_condition=SCRIPT_RUNNER_ERROR,
            qc_lot_number="1004-0000-0000-0052",
            scan_lot_file=False,
            qc_level=self.po.quality_control.qc_level_2,
            qc_policy_enabled=True
        )

        self.logging.info(TEST_STEP + "#7 Error QC for lot 1 level 1")
        self.override_strip_barcode(1)
        self.execute_dry_lcf(
            log_in=False,
            scan_lot_file=False,
            error_condition="ERROR_ERRMON_DOOR_OPEN",
            qc_lot_number="1005-0000-0000-0051",
            qc_level=self.po.quality_control.qc_level_1,
            qc_policy_enabled=True,
            progress_check=self.create_failed_qc_by_opening_door
        )
        self.handle_door_open_alert_and_return_to_home()

        self.logging.info(TEST_STEP + "#8 Fail PT for lot 2, needs QC")
        self.override_strip_barcode(2)
        log = self.execute_dry_lcf(
            log_in=False,
            scan_lot_file=False,
            error_condition=SCRIPT_RUNNER_ERROR,
            sample_type="capillary",
            assay="hba1c",
            expect_expired=True
        )
        assert UI_STRINGS.QC_EXPIRED in log, "Did not get QC warning on failed lot"
        self.handle_expired_qc_and_return_to_home()

        self.logging.info(TEST_STEP + "#9 Error QC for lot 2 level 2")
        self.execute_dry_lcf(
            log_in=False,
            scan_lot_file=False,
            error_condition="ERROR_ERRMON_DOOR_OPEN",
            qc_lot_number="1006-0000-0000-0052",
            qc_level=self.po.quality_control.qc_level_2,
            qc_policy_enabled=True,
            progress_check=self.create_failed_qc_by_opening_door
        )
        self.handle_door_open_alert_and_return_to_home()

        self.logging.info(TEST_STEP + "#10 Pass QC for lot 1 level 2")
        self.override_strip_barcode(1)
        self.execute_dry_lcf(
            log_in=False,
            scan_lot_file=False,
            error_condition=SCRIPT_RUNNER_ERROR,
            qc_lot_number="1007-0000-0000-0052",
            qc_policy_enabled=True,
            qc_level=self.po.quality_control.qc_level_2,
        )

        self.logging.info(TEST_STEP + "#11 Pass QC for lot 2 level 1")
        self.override_strip_barcode(2)
        self.execute_dry_lcf(
            log_in=False,
            scan_lot_file=False,
            error_condition=SCRIPT_RUNNER_ERROR,
            qc_lot_number="1008-0000-0000-0051",
            qc_level=self.po.quality_control.qc_level_1,
            qc_policy_enabled=True
        )

        self.logging.info(TEST_STEP + "#12 Pass PT for lot 1")
        self.override_strip_barcode(1)
        self.execute_dry_lcf(
            log_in=False,
            scan_lot_file=False,
            error_condition=SCRIPT_RUNNER_ERROR,
            sample_type="capillary",
            assay="hba1c"
        )

        self.logging.info(TEST_STEP + "#13 Pass PT for lot 2")
        self.override_strip_barcode(2)
        self.execute_dry_lcf(
            log_in=False,
            scan_lot_file=False,
            error_condition=SCRIPT_RUNNER_ERROR,
            sample_type="capillary",
            assay="hba1c"
        )

        self.logging.info(TEST_STEP + "#14/15 Disable 'Required for new lot'")
        self._wait_for_helper(settings_add_qc(QC_REQUIRE_AFTER_NEW_LOT, 0))
        self._wait_for_helper(settings_load())
        self.sleep(5)

        self.logging.info(TEST_STEP + "#16 Pass PT for lot 3")
        self.override_strip_barcode(3)
        self.execute_dry_lcf(
            log_in=False,
            error_condition=SCRIPT_RUNNER_ERROR,
            lot_file="dry_lcfs/same_limits_3.lct",
            scan_lot_file=True,
            sample_type="capillary",
            assay="hba1c",
            expect_expired=False
        )

        self.logging.info(TEST_COMPLETE + title)
