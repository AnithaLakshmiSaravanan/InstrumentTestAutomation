from tests_file_system.base_test_lcf import BaseTestLcf


class TestLcfWrongVersionHeader(BaseTestLcf):

    @classmethod
    def setup_class(cls, **kwargs):
        super(TestLcfWrongVersionHeader, cls).setup_class(**kwargs)
        cls.do_login_admin()

    def test_lcf_wrong_version(self):
        self.log_start("Test installing LCF with invalid version")
        assert self.overwrite_and_program_new_lot_file(lct_file_path="lcf_errors/v0_99_ultra_1234567.lct"), 'Error programming new tag.'
        self.attempt_load_and_check_unusable_lot_file_via_workflow(
            lot_file_no="1234567",
            error_code=109,
            expected_sub_code="2217",
            error_detail="ERROR_LOTFILE_INVALID [2217], - This version of SW does not support LCF v0.99",
            install=True,
            qc=False,
            lot_file_invalid=True,
        )
        self.log_complete()

    def test_lcf_wrong_header(self):
        self.log_start("Test installing LCF with invalid NFC header")
        # This is where LCT file has had first few bytes corrupted
        assert self.overwrite_and_program_new_lot_file(lct_file_path="lcf_errors/invalid_tag_header.lct"), 'Error programming new tag.'
        self.attempt_load_and_check_unusable_lot_file_via_workflow(
            lot_file_no="1234567",
            error_code=106,
            error_detail="NFC Tag has incorrect version (Maj=0 Min=4)",
            install=True,
            qc=False,
            lot_file_invalid=True,
        )
        self.log_complete()

