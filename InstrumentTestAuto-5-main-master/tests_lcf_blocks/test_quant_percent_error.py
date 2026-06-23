from framework.assay_general.base_test_general import BaseTestGeneral
from framework.assay_general.constants import ERROR_CODE_MAX_DIFF_EXCEEDED
from framework.immuno.immuno_constants import ERROR_THRESHOLD_MAX_DIFF_EXCEEDED

class TestQuantPercentError(BaseTestGeneral):

    @classmethod
    def setup_class(cls, **kwargs):
        super(TestQuantPercentError, cls).setup_class(**kwargs)
        cls.do_login_admin()

    def test_quant_percent_error_abs(self):
        self.log_start("Quantitative Percent Thresholding Absolute Error")
        # V5P2-SSYSREQ-17761 Read Quant Threshold Percent block
        # V5P2-SSYSREQ-17770 Difference too much
        # V5P2-SSYSREQ-17769 Allowable diff is absolute
        # V5P2-SSYSREQ-17767 calc max diff between average and its constituent results
        # V5P2-SSYSREQ-17764 Thresh percent Hi Sens select
        # V5P2-SSYSREQ-20829 Sense switch block

        self.override_strip_barcode(1)
        log = self.execute_dry_lcf(
            log_in=False,
            lot_file='quant_thresh_percent/quant_thresh_percent_average_error_abs.lct',
            assay='NTProBNP',
            sample_type='plasma',
            script_end_indicator=ERROR_THRESHOLD_MAX_DIFF_EXCEEDED
        )

        error_code = self.get_error_code_from_tr(block_number=3)
        assert (error_code == ERROR_CODE_MAX_DIFF_EXCEEDED), 'FAIL: Error code not generated - Test should have Error.'

        self.log_complete()

    def test_quant_percent_error_percent(self):
        self.log_start("Quantitative Percent Thresholding Percent Error")
        # V5P2-SSYSREQ-17761 Read Quant Threshold Percent block
        # V5P2-SSYSREQ-17770 Difference too much
        # V5P2-SSYSREQ-17768 Allowable diff is percentage
        # V5P2-SSYSREQ-17767 calc max diff between average and its constituent results
        # V5P2-SSYSREQ-17765 Thresh Percent Range select

        self.override_strip_barcode(2)
        log = self.execute_dry_lcf(
            log_in=False,
            lot_file='quant_thresh_percent/quant_thresh_percent_average_error_percent.lct',
            assay='NTProBNP',
            sample_type='plasma',
            script_end_indicator=ERROR_THRESHOLD_MAX_DIFF_EXCEEDED
        )

        error_code = self.get_error_code_from_tr(block_number=3)
        assert (error_code == ERROR_CODE_MAX_DIFF_EXCEEDED), 'FAIL: Error code not generated - Test should have Error.'

        self.log_complete()
