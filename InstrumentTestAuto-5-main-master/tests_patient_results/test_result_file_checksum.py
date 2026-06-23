import os
import shutil

from framework.assay_general.base_test_general import BaseTestGeneral
from framework.assay_general.constants import ERROR_FILE_BUFFER_TOO_SMALL, ERROR_FILE_IS_CORRUPT, GENERAL_USER_PWD, \
    INSTRUMENT_RESULTS_DIR, ERROR_END_OF_FILE, ERROR_FILE_OPEN_FAIL, TR_SHOW_ERRORS, TR_SHOW_OK, DEFAULT_STRIP_NUMBER
from framework.immuno.base_test_immuno import ERROR_IMMUNO_PROCESSING
from framework.test.base_constants import TEST_STEP, ASSERTION_ERROR
from framework.test.test import BaseTestCase

RESULTS_DIR = "\\" + INSTRUMENT_RESULTS_DIR


class TestResultChecksum(BaseTestGeneral):
    """
    This is the container class for the tests which test requirements V5P2-SSYSREQ-15636 and V5P2-SSYSREQ-15637
    which relate to the Patient test result and Quality Control test result file checksums.
    """
    to_remove = []
    last_pt_filename = None  # patient test result filename
    last_qc_filename = None  # quality control test filename

    @classmethod
    def teardown_class(cls, **kwargs):
        for _file in cls.to_remove:
            if os.path.exists(_file):
                os.remove(_file)
        super(TestResultChecksum, cls).teardown_class()

    @classmethod
    def _get_result_number(cls, filename):
        return os.path.splitext(filename)[0].split('_')[1]

    def _tr_show_from_filename(self, result_filename):
        return self.application.show_results(self._get_result_number(result_filename))

    @staticmethod
    def _delete_byte(filepath, position):
        """Deletes the byte at the start, middle, or end of a file.

        Args:
            filepath (str): The path to the file.
            position (int): 1, 2 or 3 to indicate delete first byte, middle byte or last byte in the file.
        """
        try:
            file_size = os.path.getsize(filepath)
            with open(filepath, 'rb') as infile:
                content = bytearray(infile.read())

                if position == 1:
                    position = 0
                elif position == 2:
                    position = file_size // 2
                else:  # index_to_delete ==3
                    position = file_size - 1

                del content[position]

                with open(filepath, 'wb') as outfile:
                    outfile.write(content)

        except IOError as e:
            print("Error reading or writing file:", e)

    def _run_test(self, result_file, corruption_value=None, expected_error=ERROR_FILE_IS_CORRUPT, error_condition=None,
                  positions=(1, 2, 3)):
        self.logging.info("*** Setup: Verify original file can be read")
        # Send the file back to Freya and read the results
        self.send_file_to_freya(result_file, RESULTS_DIR)
        self.wait_for_serial_output(TR_SHOW_OK, error_condition=list(TR_SHOW_ERRORS), test_step=True,
                                    wrapped_command=self._tr_show_from_filename(result_file))

        self.logging.info("*** Setup: Backup the result file for corrupting the original file")
        backed_result_file = 'back_' + result_file
        shutil.copyfile(result_file, backed_result_file)
        TestResultChecksum.to_remove.append(backed_result_file)

        for position in positions:  # position: {1: start, 2: middle, 3: end}
            res_num = int(self._get_result_number(result_file))

            self.logging.info(TEST_STEP + "Generate new number/filename for corrupted result file")
            new_filename = self.result_filename_from_tsn(res_num + 2 * position)
            if new_filename != result_file:
                shutil.copyfile(result_file, new_filename)
                TestResultChecksum.to_remove.append(new_filename)

            self.logging.info(TEST_STEP + "Running corrupted file test {} for {}".format(position, self.testId))
            if corruption_value:
                self.corrupt_file_data(new_filename, position, corruption_value)
            else:
                self._delete_byte(new_filename, position)
            self.send_file_to_freya(new_filename, RESULTS_DIR)
            self.wait_for_serial_output(expected_error, error_condition=error_condition, test_step=True,
                                        wrapped_command=self._tr_show_from_filename(new_filename))

    def test_000_initialization(self):
        """
        This is effectively setup_class.  Generate a QC and a Patient test result. Send them to the Pi.
        """
        self.log_start("test_000_initialization")
        LOT_NUMBER = "7777777"

        login_log = self.do_login(GENERAL_USER_PWD)
        assert "Operator log in failed:" not in login_log, ASSERTION_ERROR + "Login Failed"

        self.logging.info("Generating patient test result")
        test_run_log = self.run_dry_patient_test(
            error_condition=ERROR_IMMUNO_PROCESSING,
            strip_lot=(LOT_NUMBER, DEFAULT_STRIP_NUMBER),
            lot_file="dry_lcf_lct/V11-DRY-SARS-CoV-2-Ag-Ultra-Positive.lct",
            test_type="covidanti",
            sample_type="nasal",
            script_timeout=150,
            clear_timestamps=False)
        assert test_run_log, ASSERTION_ERROR + "Patient test did not generate a result"

        self.logging.info("Generating QC test result")
        test_run_log = self.run_dry_qc_test(
            error_condition=ERROR_IMMUNO_PROCESSING,
            strip_lot=(LOT_NUMBER, DEFAULT_STRIP_NUMBER),
            qc_lot_number="1008-8888-8800-0122",
            script_timeout=150)
        assert test_run_log, ASSERTION_ERROR + "QC test did not generate a result"

        available_result_files = BaseTestCase.get_result_files()
        self.logging.info("Available result files: {}".format(available_result_files))

        [TestResultChecksum.last_pt_filename,
         TestResultChecksum.last_qc_filename] = [str(x) for x in available_result_files[-2:]]
        self.logging.info(TEST_STEP + "Add test result to list to remove checksum for")
        TestResultChecksum.to_remove = []
        for _file in [TestResultChecksum.last_pt_filename,
                      TestResultChecksum.last_qc_filename]:
            self.fetch_file_from_freya(_file, RESULTS_DIR)

            # The fetched file will be stored with a name `\results\TR_XXXXX.dat`.
            # ('\' being part of the filename and not a path separator).
            stored_filename = "\\results\\" + _file
            if os.path.exists(stored_filename):
                os.rename(stored_filename, _file)
                TestResultChecksum.to_remove.append(_file)

        self.log_complete()

    def test_srs_3835_3836_1_patient_result_checksum_no_size_change(self):
        """
        Test to verify that viewing results from a stored result file requires checksum validation
        when there's no size change of the file involved during corruption.
        """
        self.log_start("test_V5P2-SSYSREQ-15636_15637_1_patient_result_checksum_no_size_change")
        self._run_test(TestResultChecksum.last_pt_filename, corruption_value=5, expected_error=ERROR_FILE_IS_CORRUPT,
                       error_condition=[TR_SHOW_OK, ERROR_FILE_OPEN_FAIL, ERROR_FILE_BUFFER_TOO_SMALL, ERROR_END_OF_FILE])
        self.log_complete()

    def test_srs_3835_3836_2_patient_result_file_size_change(self):
        """
        Test to verify that viewing results from a stored result file checks file size before
        validating the checksum value
        """
        self.log_start("test_V5P2-SSYSREQ-15636_15637_2_patient_result_file_size_change")
        # Don't provide corruption value so byte is removed instead of changed, reducing the file size.
        self._run_test(TestResultChecksum.last_qc_filename, positions=[1], expected_error=ERROR_FILE_BUFFER_TOO_SMALL,
                       error_condition=[ERROR_FILE_OPEN_FAIL, ERROR_FILE_IS_CORRUPT, ERROR_END_OF_FILE, TR_SHOW_OK])
        self._run_test(TestResultChecksum.last_pt_filename, positions=[2, 3], expected_error=ERROR_END_OF_FILE,
                       error_condition=[TR_SHOW_OK, ERROR_FILE_OPEN_FAIL, ERROR_FILE_IS_CORRUPT,
                                        ERROR_FILE_BUFFER_TOO_SMALL])
        self.log_complete()

    def test_srs_3835_3836_3_qc_result_checksum_no_size_change(self):
        """
        Test to verify that viewing results from a stored QC test result file requires checksum
        validation when there's no size change of the file involved during corruption.
        """
        self.log_start("test_V5P2-SSYSREQ-15636_15637_3_qc_result_checksum_no_size_change")
        self._run_test(TestResultChecksum.last_qc_filename, corruption_value=12, expected_error=ERROR_FILE_IS_CORRUPT,
                       error_condition=[TR_SHOW_OK, ERROR_FILE_OPEN_FAIL, ERROR_FILE_BUFFER_TOO_SMALL, ERROR_END_OF_FILE])
        self.log_complete()

    def test_srs_3835_3836_4_qc_result_file_size_change(self):
        """
        Test to verify that viewing results from a stored QC test result file checks file size before
        validating the checksum value
        """
        self.log_start("test_V5P2-SSYSREQ-15636_15637_4_qc_result_file_size_change")
        # Don't provide corruption value so byte is removed instead of changed, reducing the file size.
        self._run_test(TestResultChecksum.last_qc_filename, positions=[1], expected_error=ERROR_FILE_BUFFER_TOO_SMALL,
                       error_condition=[ERROR_FILE_OPEN_FAIL, ERROR_FILE_IS_CORRUPT, ERROR_END_OF_FILE, TR_SHOW_OK])
        self._run_test(TestResultChecksum.last_qc_filename, positions=[2, 3], expected_error=ERROR_END_OF_FILE,
                       error_condition=[TR_SHOW_OK, ERROR_FILE_OPEN_FAIL, ERROR_FILE_IS_CORRUPT,
                                        ERROR_FILE_BUFFER_TOO_SMALL])
        self.log_complete()
