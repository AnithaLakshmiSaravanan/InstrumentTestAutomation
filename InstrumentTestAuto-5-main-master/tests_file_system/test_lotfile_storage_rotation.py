from __future__ import absolute_import

from framework.assay_general.base_test_general import BaseTestGeneral
from framework.assay_general.constants import (INSTRUMENT_LCF_DIR, TEST_MANAGEMENT_GUI, SETTINGS_SCREEN,
                                               DEFAULT_STRIP_NUMBER)
from framework.test.base_constants import ASSERTION_ERROR, TEST_STEP, ERROR_STATUS
from tests_patient_results.test_INR_verify_tr_file_parameters import GENERAL_USER_USERNAME

MAX_LOT_FILES = 1000

LEAST_RECENT_RUN_LOT_NUM = "1000005"  # Installed 3rd, run 1st
LEAST_RECENT_RUN_LCF = "dry_lcf_lct/V13-DRY-HbA1c-inRange-UoM_1000005.lct"
MOST_RECENT_RUN_LOT_NUM = "1234567"  # Installed 1st, run 2nd
MOST_RECENT_RUN_LCF = "dry_lcf_lct/Dry_CRP_v11_Plasma35o0_QCPass_NoBiasCheck.lct"
OLDEST_NEVER_RUN_LOT_NUM = "5000769"  # Installed 2nd but never run
OLDEST_NEVER_RUN_LCF = "dry_lcf_lct/DRY_CRP_v12_PTInRange155_QCL1L2Pass_LongRun.lct"
NEW_LOT_NUM = "7777777"
NEW_LCF = "dry_lcf_lct/V11-DRY-SARS-CoV-2-Ag-Ultra-Positive.lct"

class TestOverwriteMaxLCF(BaseTestGeneral):
    """
    Verify V5P2-SSYSREQ-14503 "The software shall delete the Lot file which has not been accessed for the longest
    period if there is insufficient space to store the new Lot File."
    This example explains the spirit of this test:
        Lot 1 installed at 1pm (MOST_RECENT_RUN_LCF)
        Lot 2 installed at 2pm (OLDEST_NEVER_RUN_LCF)
        Lot 3 installed at 3pm (LEAST_RECENT_RUN_LCF)
        Lot 4 installed at 4pm
        Lot 5 installed at 5pm
        ... install up to 1000 ...
        Lot 3 is run at 6pm (LEAST_RECENT_RUN_LCF)
        Lot 1 is run at 7pm (MOST_RECENT_RUN_LCF)
        Lot 1001(NEW_LCF) installed at 8pm -> Lot 2(OLDEST_NEVER_RUN_LCF) is deleted to make way for Lot 1001(NEW_LCF)

    Duration: 12 minutes
    """
    @classmethod
    def setup_class(cls, nfc_tag='', nfc_fail_hard=False, assay='inr', disable_spectro_cal_init=False):
        super(TestOverwriteMaxLCF, cls).setup_class()
        cls.do_login_user()

    def _return_home_from_tst_management(self):
        self.touch_ui_object(self.po.settings_po.back_button)
        self.wait_for_serial_output(SETTINGS_SCREEN)
        self.touch_ui_object(self.po.settings_po.home_button)
        self.wait_for_serial_output("SCRN_HOME")

    def _return_tst_management_after_install_lcf(self):
        self.wait_for_serial_output("NFC Manual Lot Install, GUI response yes, scan another", test_step=True,
                                    timeout=20)
        # clear out serial buffer
        self.last_serial_data = None
        self.touch_ui_object(self.po.settings_po.back_button)
        self.wait_for_serial_output(TEST_MANAGEMENT_GUI)

    def _program_then_install_lcfs(self, lcfs):
        self.navigate_to_tst_management(user=GENERAL_USER_USERNAME)
        for lcf in lcfs:
            self.overwrite_and_program_new_lot_file(lct_file_path=lcf)
            self.touch_ui_object(self.po.settings_po.install_lcf, "SCRN_INST_LOTC")
            self._return_tst_management_after_install_lcf()
        self._return_home_from_tst_management()

    def test_max_lcfs(self):
        self.log_start("The software shall delete the Lot file which has not been accessed for the longest period if "
                       "there is insufficient space to store the new Lot File.", "Release-CI")

        self.logging.info(TEST_STEP + "Install  lot files from settings menu")
        self._program_then_install_lcfs([MOST_RECENT_RUN_LCF, OLDEST_NEVER_RUN_LCF, LEAST_RECENT_RUN_LCF])

        self.logging.info(TEST_STEP + "Copy LCF so we have maximum number of LCFs stored")
        self.copy_file(INSTRUMENT_LCF_DIR, MOST_RECENT_RUN_LOT_NUM + ".LCF", MAX_LOT_FILES - 3)  # we installed 3 LCFs
        self.copy_file(INSTRUMENT_LCF_DIR, MOST_RECENT_RUN_LOT_NUM + ".LSC", MAX_LOT_FILES - 3)
        self.logging.info("*** LAST SERIAL DATA ***\n{}\n **** END LAST SERIAL ****".format(self.last_serial_data))

        self.logging.info(TEST_STEP + "Verify the maximum number of LCFs exist")
        lcf_list = self.file_dir(INSTRUMENT_LCF_DIR)
        num_lot_files = lcf_list.count(".LCF")
        assert num_lot_files == MAX_LOT_FILES, (
                ASSERTION_ERROR + "Expected {} lot files, got {}".format(MAX_LOT_FILES, num_lot_files))

        self.logging.info(TEST_STEP + "Run a patient test with HbA1c lot file, this will be least recently accessed")
        self.wake_screen()
        hba1c_log = self.run_dry_patient_test(strip_lot=(LEAST_RECENT_RUN_LOT_NUM, DEFAULT_STRIP_NUMBER),
                                              test_type="hba1c", sample_type="capillary")
        assert ERROR_STATUS not in hba1c_log, ASSERTION_ERROR + "Error encountered during HbA1c test"

        self.logging.info(TEST_STEP + "Run a patient test with CRP lot file, more recently accessed")
        crp_log = self.run_dry_patient_test(strip_lot=(MOST_RECENT_RUN_LOT_NUM, DEFAULT_STRIP_NUMBER), test_type="crp",
                                            sample_type="plasma")
        assert ERROR_STATUS not in crp_log, ASSERTION_ERROR + "Error encountered during CRP test"


        self.logging.info(TEST_STEP + "Install Ultra(new) LCF while maximum number of lot files exist")
        self.overwrite_and_program_new_lot_file(lct_file_path=NEW_LCF)
        self.settings_install_lcf(do_login=False, user=GENERAL_USER_USERNAME)

        self.logging.info(TEST_STEP + "Verify oldest and never-used lot file deleted & new lot file is installed")
        lcf_list_after_install = self.file_dir(INSTRUMENT_LCF_DIR)
        num_lot_files_after_install = lcf_list_after_install.count(".LCF")
        num_lot_scripts_after_install = lcf_list_after_install.count(".LSC")
        assert NEW_LOT_NUM in lcf_list_after_install, \
            ASSERTION_ERROR + "New lot file is not present in lot directory, should have been installed."
        assert OLDEST_NEVER_RUN_LOT_NUM not in lcf_list_after_install, \
            ASSERTION_ERROR + ("Least recently installed and never accessed lot file was not removed. "
                               "{} lot files and {} lot scripts are stored".format(num_lot_files_after_install,
                                                                                   num_lot_scripts_after_install))
        assert num_lot_files_after_install == MAX_LOT_FILES, \
            ASSERTION_ERROR + ("Expected maximum number of LCFs to be stored, got {}".format(num_lot_files_after_install))
        assert num_lot_scripts_after_install == MAX_LOT_FILES, \
            ASSERTION_ERROR + ("Expected maximum number of LSCs to be stored, got {}".format(num_lot_scripts_after_install))

        self.log_complete()
