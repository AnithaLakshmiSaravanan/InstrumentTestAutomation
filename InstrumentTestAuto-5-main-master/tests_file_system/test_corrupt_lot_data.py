import hashlib
import os

from framework.test.base_constants import OK_STATUS
from tests_file_system.base_test_lcf import BaseTestLcf
LOT_DIRECTORY = r"\LOT"
LOT_NUMBER = "7777777"
LOT_FILE = "dry_lcf_lct/V11-DRY-SARS-CoV-2-Ag-Ultra-Positive.lct"

class TestCorruptLotData(BaseTestLcf):

    @classmethod
    def setup_class(cls, **kwargs):
        super(TestCorruptLotData, cls).setup_class(**kwargs)
        cls.do_login_admin()

    def teardown(self):
        self.delete_lot(LOT_NUMBER)

    @staticmethod
    def file_hash(filename):
        # Create SHA-256 hash object
        sha256_hash = hashlib.sha256()

        # Open the file in binary mode and read the entire file
        with open(filename, "rb") as file:
            file_data = file.read()
            sha256_hash.update(file_data)
        # Return the hexadecimal SHA-256 hash of the file
        return sha256_hash.hexdigest()

    def load_lot_file_and_corrupt(self, extension):
        assert self.overwrite_and_program_new_lot_file(lct_file_path=LOT_FILE), 'Error programming new tag.'
        self.settings_install_lcf(do_login=False)
        self.wait_for_serial_output(OK_STATUS,
                                    wrapped_command="FILE DIR LOT")
        # Corrupt lot file on SD card
        lot_filename, lot_dir = LOT_NUMBER + extension, LOT_DIRECTORY
        filename_on_pi = (lot_dir + "\\" + lot_filename).lower()
        self.fetch_file_from_freya(file_to_fetch=lot_filename, directory_to_fetch_from=lot_dir)
        os.rename(filename_on_pi, lot_filename)
        pre_corrupt_hash = self.file_hash(lot_filename)
        self.corrupt_file_data(filename=lot_filename, position=3)
        post_corrupt_hash = self.file_hash(lot_filename)
        self.logging.info(f"Pre corruption hash:  {pre_corrupt_hash}\nPost corruption hash: {post_corrupt_hash}")
        assert pre_corrupt_hash != post_corrupt_hash, "File corruption failed"
        self.send_file_to_freya(source_file_path=lot_filename, destination_directory=lot_dir)
        return LOT_NUMBER

    def test_lcf_wrong_checksum(self):
        self.log_start("Test loading LCF with invalid checksum")

        lot = self.load_lot_file_and_corrupt(".LCF")

        self.attempt_load_and_check_unusable_lot_file_via_workflow(
            lot_file_no=lot,
            error_code=109,
            expected_sub_code="2231",
            error_detail="ERROR_LOTFILE_SHA256_FAILED",
            install=False,
        )

        self.log_complete()

    def test_lsc_wrong_checksum(self):
        self.log_start("Test loading lot script with invalid checksum")

        lot = self.load_lot_file_and_corrupt(".LSC")

        self.attempt_load_and_check_unusable_lot_file_via_workflow(
            lot_file_no=lot,
            error_code=109,
            expected_sub_code="2232",
            error_detail="ERROR_LOTFILE_SHA256_FAILED",
            install=False,
        )

        self.log_complete()
