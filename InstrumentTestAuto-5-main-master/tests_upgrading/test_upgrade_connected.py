from __future__ import absolute_import

import os

from framework.assay_general.TR_File import TestResultFile
from framework.assay_general.TR_List import TestResultList
from framework.assay_general.constants import CLOSE_DOOR_INDICATOR
from framework.config.ui_strings import UI_STRINGS
from framework.test.base_constants import TEST_STEP
from tests_file_system.operator import Operator
from tests_file_system.operator_constants import USER
from tests_qc_policy.qc_policy_constants import MANAGEMENT_BY_TYPE, BASIS_MANDATORY_OVERRIDE
from tests_upgrading.BaseTestUpgrade import BaseTestUpgrade

# LCF
DDIMER_LCF_FILE = 'framework/nfc/tag_files/tag_binaries/ddimer_binaries/Master_D-Dimer_1000243_automated_upgrades_uom.lct'
# Directories to check CRCs of all (settings) files therein
SETTINGS_DIRS = ["guiSettings", "uom", "operator", "settings", "lot", "qc"]

EXPECTED_OVERRIDE_COMMENT = "Aaa"


class TestUpgradeConnected(BaseTestUpgrade):

    def _initiate_patient_with_override(self, assay, sample_type, scan_lot_file):
        self._select_patient_test_from_home_screen()
        self.touch_ui_object(self.po.shared_objects.next_button)
        self._confirm_patient_no_details()
        self._open_door_and_insert_strip(scan_lot_file=scan_lot_file)
        self._select_sample_type(assay=assay, sample_type=sample_type)
        self.wait_for_serial_output(UI_STRINGS.QC_EXPIRED, test_step=True)
        self.sleep(2)
        self.touch_ui_object(self.po.alerts.alert029_qc_override.override_button_alert029)
        self.sleep(2)

    def run_override(self, scan_lot_file):
        self.logging.info(TEST_STEP + "Initiate patient test")
        self._initiate_patient_with_override(assay="D-Dimer", sample_type="plasma",
                                             scan_lot_file=scan_lot_file)
        self.logging.info(TEST_STEP + "Enter short QC override comment")
        self.text_entry(EXPECTED_OVERRIDE_COMMENT, start_upper=True)
        self.sleep(2)
        self.touch_ui_object(self.po.alerts.alert004_qc_override_comment.override_reason_confirm_button_alert004)

        self.logging.info(TEST_STEP + "Perform patient test, accept the result and return home")
        self.wait_for_serial_output(CLOSE_DOOR_INDICATOR, test_step=True)
        self._close_the_door()
        self.complete_to_end()

    def test_upgrade_connected(self):
        """Perform the automated upgrade.

            1. Load and install initial `BASELINE_TAG` image
            2. Run a patient test
            3. Get TR SHOW result
            4. Load and upgrade to `NEW_RELEASE_TAG` image
            5. Check TR SHOW result is still valid
            6. Run another test

        For connected-mode test:
            *Operators (added/removed operators retained, passwords retained)
            Connect settings (settings dump before and after and compare)
            QC policy (need connected version)
            QC status as well as policy

        """
        self.logging.info('*** Test Start: System upgrade')

        baseline_tag = os.environ['BASELINE_TAG']
        self.logging.info(f"Baseline version install from env: {baseline_tag}")
        baseline_version = self.attempt_sw_upgrade(baseline_tag)
        self.logging.info('Starting SW version: {}'.format(baseline_version))

        assert self.overwrite_and_program_new_lot_file(lct_file_path=DDIMER_LCF_FILE)

        # Set up operators and settings before upgrade, incl QC policy
        # see also tests_qc_policy/test_qc_override_comment.py
        self.logging.info(TEST_STEP + 'Add general & admin role Connect operators')
        general_operator = Operator(username='yazz', password='coldcut', role=USER)
        general_operator.add_to_instrument(self)
        admin_operator = Operator(username='rick', password='nggyu')
        admin_operator.add_to_instrument(self)

        settings = {"QCManagement": MANAGEMENT_BY_TYPE,
                    "QCBasis": BASIS_MANDATORY_OVERRIDE,
                    }
        self.settings_add_and_load(settings)

        self.logging.info(TEST_STEP + 'Log in as {} Connect operator'.format(general_operator.username))

        self.do_connected_login(username=general_operator.username, password=general_operator.password)

        # Run a patient test
        self.run_override(scan_lot_file=True)

        # Get the previous patient test result
        baseline_tr = sorted(TestResultList().get_list_of_results())[-1]
        baseline_tr_show = TestResultFile(baseline_tr)
        self.logging.info('TR before upgrade: {}'.format(baseline_tr))

        # Get baselines for settings
        baseline_stickies = self.get_stickies()
        baseline_crcs = {}
        for path in SETTINGS_DIRS:
            baseline_crcs[path] = self.get_crcs_from_dir(path)

        log = self.wait_for_serial_output("RSP:{TYPE:qc, STATUS:OK_STATUS",
                                          wrapped_command="qc status 1000243 3")
        assert "Overall QC status is INVALID" in log, "Did not get expected QC status before upgrade, got: {}".format(
            log)

        new_release_tag = os.environ['NEW_RELEASE_TAG']
        self.logging.info(f"New release version install from env: {new_release_tag}")
        new_release_version = self.attempt_sw_upgrade(new_release_tag)
        self.logging.info('Ending SW version: {}'.format(new_release_version))

        # Retrieve the patient test result again
        new_release_tr = sorted(TestResultList().get_list_of_results())[-1]
        new_release_tr_show = TestResultFile(new_release_tr)
        self.logging.info('TR after upgrade: {}'.format(new_release_tr))

        # Check version has changed over upgrade
        assert new_release_version != baseline_version, \
            'FAIL: SW version has not changed over upgrade'
        # Check most recent result number hasn't changed over upgrade
        assert new_release_tr == baseline_tr, \
            'FAIL: Most recent test result file has changed over upgrade'
        self.compare_results_across_versions(baseline_tr_show, new_release_tr_show)

        # Check settings versus baseline, if we could fetch them in old version
        # (older SW did not have command in Release_CI)
        if baseline_stickies:
            new_stickies = self.get_stickies()
            assert new_stickies == baseline_stickies, \
                'FAIL: EEPROM stickies have changed over upgrade'
            self.logging.info('EEPROM stickies are unchanged over upgrade')
        new_crcs = {}
        for path in SETTINGS_DIRS:
            new_crcs[path] = self.get_crcs_from_dir(path)
            assert new_crcs[path] == baseline_crcs[path], \
                f'FAIL: CRCs for files in {path} have changed over upgrade'
            self.logging.info(f'CRCs for {len(path)} files in {path} are unchanged over upgrade')

        # Check operators are retained over upgrade
        self.do_connected_login(username=general_operator.username, password=general_operator.password)

        # Check QC status is same
        log = self.wait_for_serial_output("RSP:{TYPE:qc, STATUS:OK_STATUS",
                                          wrapped_command="qc status 1000243 3")
        assert "Overall QC status is INVALID" in log, "Did not get expected QC status after upgrade, got: {}".format(
            log)

        # Run a patient test again to make sure it works, this also confirms that lot file is maintained by upgrade
        self.run_override(scan_lot_file=False)

        checklist = [
                        ("INFO | Software Version: " + new_release_version, "Could not find new version in audit log"),
                    ] + self.retrieve_wireless_messages(baseline_version, new_release_version) + [
                        ("INFO | Software Version: " + baseline_version, "Could not find old version in audit log"),
                    ]
        self.auditlog_checklist(checklist, ordered=True)

        self.logging.info('*** Test Complete: System upgrade')
