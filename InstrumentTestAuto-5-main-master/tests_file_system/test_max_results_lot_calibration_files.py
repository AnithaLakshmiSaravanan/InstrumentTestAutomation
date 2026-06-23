from __future__ import absolute_import
from framework.application.application import add_test_results
from framework.assay_general.TR_List import TestResultList
from framework.assay_general.base_test_general import BaseTestGeneral
from framework.assay_general.constants import INSTRUMENT_AUDITLOG_DIR, INSTRUMENT_LCF_DIR
from framework.test.base_constants import ASSERTION_ERROR, TEST_COMPLETE, TEST_START, TEST_STEP

MAX_LOT_FILES = 1000
MAX_RESULT_FILES = 1000
MAX_PIX_FILES = 200  # We only store 200 spectrometer scan logs, V5P2-SSYSREQ-18334
MES_FILE_EXT = ".MES"
PIX_FILE_EXT = ".PIX"
TR_ADD_TIMEOUT = 150  # This is based on adding 500 results, it will need to be increased if adding > 500 results
MES_PIX_FILENAME_LENGTH = 8
TR_ADD_SUCCESS = "TR_INDEX.OLD Add entry successful, seqNumber =  {}"

class TestMaxResultsLotCalibrationFiles(BaseTestGeneral):
    """
    V5P2-SSYSVRF-16602 Copy LCF, LSC, MES and PIX files to generate the maximum number of each, then use TR ADD/QCADD
    to generate the maximum number of test results.  Run a patient test to verify that the instrument can do so
    when the filesystem contains full capacity of results and lot files.

    Duration: ~25m
    """
    def test_max_results_lcfs(self):
        self.logging.info(TEST_START +
                          "V5P2-SSYSVRF-16602 Maximum number of LCFs and Test Results can be stored on the instrument")

        self.logging.info(TEST_STEP + "Install a lot file then copy it so there are Max - 1 LCFs in the lot directory")
        self.overwrite_and_program_new_lot_file(lct_file_path="dry_lcf_lct/V13-DRY-HbA1c-inRange-UoM_1000005.lct")
        self.settings_install_lcf(do_login=True)
        self.copy_file(INSTRUMENT_LCF_DIR, "1000005.LCF", MAX_LOT_FILES - 2)
        self.copy_file(INSTRUMENT_LCF_DIR, "1000005.LSC", MAX_LOT_FILES - 2)

        self.logging.info(TEST_STEP + "Run a patient test with a new lot file, so maximum LCFs are installed")
        self.do_login_user()
        self.run_dry_patient_test(lot_file="dry_lcf_lct/V13-DRY-HbA1c-inRange-UoM_5001023.lct",
                                  strip_lot=("5001023", ""), test_type="hba1c", sample_type="capillary")

        self.logging.info(TEST_STEP + "Verify the maximum number of LCFs exist")
        lcf_list = self.file_dir(INSTRUMENT_LCF_DIR)
        num_lot_files = lcf_list.count(".LCF")
        assert num_lot_files == MAX_LOT_FILES, (
                ASSERTION_ERROR + "Expected {} lot files, got {}".format(MAX_LOT_FILES, num_lot_files))

        self.logging.info(TEST_STEP + "Copy MES and PIX files so there are one less than the maximum number of each")
        mes_pix_filename = TestResultList().get_last_result_number().zfill(MES_PIX_FILENAME_LENGTH)
        self.copy_file(INSTRUMENT_AUDITLOG_DIR, mes_pix_filename + MES_FILE_EXT, MAX_RESULT_FILES - 2,
                       filename_length=MES_PIX_FILENAME_LENGTH)
        self.copy_file(INSTRUMENT_AUDITLOG_DIR, mes_pix_filename + PIX_FILE_EXT, MAX_PIX_FILES - 2,
                       filename_length=MES_PIX_FILENAME_LENGTH)

        self.logging.info(TEST_STEP + "Add half of maximum results as patient & other half as QC test results")
        sticky_values = self.get_stickies()
        current_sequence_num = sticky_values["stickyTestSequenceNumber"]
        num_results_to_add = MAX_RESULT_FILES / 2
        sequence_num_after_tradd = current_sequence_num + num_results_to_add - 1
        self.wait_for_serial_output(wrapped_command=add_test_results(num_to_add=num_results_to_add),
                                    wait_for_value=TR_ADD_SUCCESS.format(sequence_num_after_tradd),
                                    timeout=TR_ADD_TIMEOUT)
        sequence_num_after_qcadd = sequence_num_after_tradd + num_results_to_add
        self.wait_for_serial_output(wrapped_command=add_test_results(result_type="qc", num_to_add=num_results_to_add),
                                    wait_for_value=TR_ADD_SUCCESS.format(sequence_num_after_qcadd),
                                    timeout=TR_ADD_TIMEOUT)

        self.logging.info(TEST_STEP + "Run a patient test while maximum number of results exist")
        self.wake_screen()
        self.run_dry_patient_test(strip_lot=("5001023", ""), test_type="hba1c", sample_type="capillary")

        self.logging.info(TEST_STEP + "Verify the maximum number of results exist, extra have been purged")
        result_list = TestResultList().get_list_of_results()
        assert len(result_list) == MAX_RESULT_FILES, (
                ASSERTION_ERROR + "Expected {} test results, got {}".format(MAX_RESULT_FILES, len(result_list)))

        self.logging.info(TEST_STEP + "Verify the maximum number of MES & PIX files exist")
        auditlog_results = self.file_dir(INSTRUMENT_AUDITLOG_DIR)
        num_mes_files = auditlog_results.count(MES_FILE_EXT)
        num_pix_files = auditlog_results.count(PIX_FILE_EXT)
        assert num_mes_files == MAX_RESULT_FILES, (
                ASSERTION_ERROR + "Expected {} MES files, got {}".format(MAX_RESULT_FILES, num_mes_files))
        assert num_pix_files == MAX_PIX_FILES, (
                ASSERTION_ERROR + "Expected {} PIX files, got {}".format(MAX_PIX_FILES, num_pix_files))

        self.logging.info(TEST_COMPLETE +
                          "V5P2-SSYSVRF-16602 Maximum number of LCFs and Test Results can be stored on the instrument")
