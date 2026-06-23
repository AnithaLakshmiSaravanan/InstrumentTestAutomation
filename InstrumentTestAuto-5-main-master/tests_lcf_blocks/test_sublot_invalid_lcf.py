from tests_file_system.base_test_lcf import BaseTestLcf


class TestSublotInvalidLcf(BaseTestLcf):

    @classmethod
    def setup_class(cls, **kwargs):
        super().setup_class(**kwargs)
        cls.do_login_admin()

    def test_sublot_invalid_row(self):
        self.log_start("Check loading LCF with invalid sublot: rows")

        self.install_load_and_check_invalid_lot_file(
            lct_file="lcf_errors/sublot_row_oo_range.lct",
            lot_file_no="1234567",
            error_code_settings=106,
            error_code_workflow=109,
            error_sub_code=2217,
            error_detail="Invalid positional range",
        )
        self.log_complete()

    def test_sublot_invalid_lane(self):
        self.log_start("Check loading LCF with invalid sublot: lanes")

        self.install_load_and_check_invalid_lot_file(
            lct_file="lcf_errors/sublot_lane_oo_range.lct",
            lot_file_no="1234567",
            error_code_settings=106,
            error_code_workflow=109,
            error_sub_code=2217,
            error_detail="Invalid positional range",
        )
        self.log_complete()
