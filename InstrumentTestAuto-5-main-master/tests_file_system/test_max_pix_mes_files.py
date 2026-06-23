from __future__ import absolute_import
import datetime
import re

from framework.application.application import format_sd_card
from framework.assay_general.TR_List import TestResultList
from framework.assay_general.base_test_general import BaseTestGeneral
from framework.assay_general.constants import INSTRUMENT_AUDITLOG_DIR, FILE_STATUS_OK_INDICATOR
from framework.test.base_constants import ASSERTION_ERROR, TEST_STEP, ANIM_MIN_WAIT
from framework.util.datacheck import are_times_within_seconds

MAX_RESULT_FILES = 1000
MAX_PIX_FILES = 200  # We only store 200 spectrometer scan logs, V5P2-SSYSREQ-18334
MES_FILE_EXT = ".MES"
PIX_FILE_EXT = ".PIX"
MES_PIX_FILENAME_LENGTH = 8
FILE_TIMESTAMP_PATTERN = r"(\D{3}\s\D{3}\s+\d{1,2}.\d\d:\d\d:\d\d.\d{4}).*PIX"
MES_PATTERN = r"\d{8}" + MES_FILE_EXT
PIX_PATTERN = r"\d{8}" + PIX_FILE_EXT
TEST_DURATION = 120  # Time it takes to run the test with LCF DRY_CRP_v12_PTInRange155_QCL1L2Pass_LongRun.lct

class TestMaxPixMes(BaseTestGeneral):
    """
    V5P2-SSYSVRF-6266 Copy MES and PIX files to generate the maximum number of each, then run a patient test to verify
    that the oldest .MES and .PIX files are purged to make space for new ones. Also verify the timestamp of the .PIX
    file.

    Duration: 1 hour 5 minutes
    """
    @classmethod
    def teardown_class(cls, **kwargs):
        # Some concern about a rig not returning to a good state after this test, so do file format before regular
        # teardown_class
        cls.wait_for_serial_output(FILE_STATUS_OK_INDICATOR, wrapped_command=format_sd_card(), timeout=TEST_DURATION)
        cls.sleep(ANIM_MIN_WAIT)
        cls.power_on_uut()
        super(TestMaxPixMes, cls).teardown_class()

    def test_max_pix_mes(self):
        self.log_start("Oldest .MES and .PIX files will be purged to make space for new files")

        self.logging.info(TEST_STEP + "Run a QC test")
        self.do_login_user()
        self.run_dry_qc_test("1000000000000162", strip_lot=("5000769", ""), script_timeout=TEST_DURATION,
                             lot_file="dry_lcf_lct/DRY_CRP_v12_PTInRange155_QCL1L2Pass_LongRun.lct")

        audit_dir_list = str(self.file_dir(INSTRUMENT_AUDITLOG_DIR))
        oldest_mes_file = re.findall(MES_PATTERN, audit_dir_list)[0]
        oldest_pix_file = re.findall(PIX_PATTERN, audit_dir_list)[0]

        self.logging.info(TEST_STEP + "Check time of PIX file is within test duration (2 minutes) of test result time")
        pix_timestamp_matches = re.findall(FILE_TIMESTAMP_PATTERN, audit_dir_list)
        pix_file_time = datetime.datetime.strptime(pix_timestamp_matches[0], '%a %b %d %H:%M:%S %Y')
        qc_result = TestResultList().get_last_result()
        #  The lot file used takes around 2 minutes to run.  'The time of test' in the test result is the start of the
        #  test, the pix file time is the end of the test, so we check they are within the duration of the test.
        assert are_times_within_seconds(qc_result.time_of_tst, pix_file_time, TEST_DURATION), (
                ASSERTION_ERROR + "File timestamp {} does not match time of test {}".format(pix_file_time,
                                                                                            qc_result.time_of_tst))

        self.logging.info(TEST_STEP + "Copy MES and PIX files so we have MAX +1 of each")
        self.copy_file(INSTRUMENT_AUDITLOG_DIR, oldest_mes_file, MAX_RESULT_FILES, filename_length=8)
        self.copy_file(INSTRUMENT_AUDITLOG_DIR, oldest_pix_file, MAX_PIX_FILES, filename_length=8)

        self.logging.info(TEST_STEP + "Run a patient test while maximum number of MES and PIX files exist")
        self.do_login_user()
        self.run_dry_patient_test(strip_lot=("5000769", ""), test_type="crp", sample_type="capillary",
                                  script_timeout=TEST_DURATION)

        self.logging.info(TEST_STEP + "Verify the maximum number of MES & PIX files exist, extra have been purged")
        auditlog_results = self.file_dir(INSTRUMENT_AUDITLOG_DIR)
        assert oldest_mes_file not in auditlog_results, ASSERTION_ERROR + "Oldest .MES file still exists"
        assert oldest_pix_file not in auditlog_results, ASSERTION_ERROR + "Oldest .PIX file still exists"

        num_mes_files = auditlog_results.count(MES_FILE_EXT)
        num_pix_files = auditlog_results.count(PIX_FILE_EXT)
        assert num_mes_files == MAX_RESULT_FILES, (
                ASSERTION_ERROR + "Expected {} MES files, got {}".format(MAX_RESULT_FILES, num_mes_files))
        assert num_pix_files == MAX_PIX_FILES, (
                ASSERTION_ERROR + "Expected {} PIX files, got {}".format(MAX_PIX_FILES, num_pix_files))

        self.log_complete()
