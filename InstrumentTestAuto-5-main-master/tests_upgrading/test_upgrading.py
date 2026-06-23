"""

Test to verify the instrument updates correctly without affecting stored patient test results

"""
from __future__ import absolute_import

import os

from framework.assay_general.TR_File import TestResultFile
from framework.assay_general.TR_List import TestResultList
from framework.immuno.base_test_ddimer import ERROR_IMMUNO_PROCESSING
from tests_upgrading.BaseTestUpgrade import BaseTestUpgrade

# LCF
DDIMER_LCF_FILE = 'framework/nfc/tag_files/tag_binaries/ddimer_binaries/Master_D-Dimer_1000243_automated_upgrades_uom.lct'
# Directories to check CRCs of all (settings) files therein
SETTINGS_DIRS = ["guiSettings", "uom", "operator", "settings", "lot"]


class TestUpgrading(BaseTestUpgrade):

    def test_upgrade(self):
        """Perform the automated upgrade.

            1. Load and install initial `BASELINE_TAG` image
            2. Run a patient test
            3. Get TR SHOW result
            4. Load and upgrade to `NEW_RELEASE_TAG` image
            5. Check TR SHOW result is still valid
            6. Run another test

        Additional checks for POC-20633:
            * Lot files (covered by existing test as it also runs test after upgrade)
            * Built-in passwords
            * Non-connect Settings: Access Control settings: .flg files under guiSettings
            * Gui settings: brightness, sounds, volume, language, 24hr/12, date format, num seperator, auto poweroff
            * EEPROM stickies (V5P2-SSYSVRF-6659)
            * Assay units

        """
        self.logging.info('*** Test Start: System upgrade')

        baseline_tag = os.environ['BASELINE_TAG']
        self.logging.info(f"Baseline version install from env: {baseline_tag}")
        baseline_version = self.attempt_sw_upgrade(baseline_tag)
        self.logging.info('Starting SW version: {}'.format(baseline_version))

        # Run a patient test
        verdict = self.execute_dry_lcf(
            error_condition=ERROR_IMMUNO_PROCESSING,
            lot_file=DDIMER_LCF_FILE,
            assay="D-Dimer",
            sample_type="PLASMA",
            script_timeout=150)
        assert verdict, 'FAIL: DDIMER failed to generate result'

        # Get the previous patient test result
        baseline_tr = sorted(TestResultList().get_list_of_results())[-1]
        baseline_tr_show = TestResultFile(baseline_tr)
        self.logging.info('TR before upgrade: {}'.format(baseline_tr))

        # Get baselines for settings
        baseline_stickies = self.get_stickies()
        baseline_crcs = {}
        for path in SETTINGS_DIRS:
            baseline_crcs[path] = self.get_crcs_from_dir(path)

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

        # Run a patient test again to make sure it works, this also confirms that lot file is maintained by upgrade
        verdict = self.execute_dry_lcf(
            error_condition=ERROR_IMMUNO_PROCESSING,
            lot_file=DDIMER_LCF_FILE,
            assay="D-Dimer",
            sample_type="PLASMA",
            script_timeout=150,
            scan_lot_file=False
        )
        assert verdict, 'FAIL: DDIMER failed to generate result - Check if QOS is negative.'

        checklist = [
                        ("INFO | Software Version: " + new_release_version, "Could not find new version in audit log"),
                    ] + self.retrieve_wireless_messages(baseline_version, new_release_version) + [
                        ("INFO | Software Version: " + baseline_version, "Could not find old version in audit log"),
                    ]
        self.auditlog_checklist(checklist, ordered=True)

        self.logging.info('*** Test Complete: System upgrade')
