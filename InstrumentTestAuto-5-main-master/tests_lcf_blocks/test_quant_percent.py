from framework.assay_general.TR_List import TestResultList
from framework.assay_general.base_test_general import BaseTestGeneral

# Which result blocks in LCF have thresholding results
THRESHOLD_RESULT_BLOCKS = [4, 6]
# Adjust for zero-indexing
THRESHOLD_RESULT_BLOCKS = [x-1 for x in THRESHOLD_RESULT_BLOCKS]
# LCF gives known values so we can expect same results every time
EXPECTED_RESULTS = [405.0, 415.0]

class TestQuantPercent(BaseTestGeneral):

    @staticmethod
    def result_dict(result):
        result_block_numbers = result.result_block_numbers
        results = {}
        for block_number in result_block_numbers:
            results[result.result_x_assay_name(block_number)]=result.result_x_raw_signal_value(block_number)
        return results

    def test_quant_percent(self):
        self.log_start("Quantitative Percent Thresholding")
        # V5P2-SSYSREQ-17761 Read Quant Threshold Percent block
        # V5P2-SSYSREQ-17766 Display position calc
        # V5P2-SSYSREQ-17765 Thresh Percent Range select
        # V5P2-SSYSREQ-17764 Thresh percent Hi Sens select
        # V5P2-SSYSREQ-17762 Range average
        # V5P2-SSYSREQ-17763 Hi Sens average

        log = self.execute_dry_lcf(
            lot_file='quant_thresh_percent/quant_thresh_percent_use_range_average.lct',
            assay='NTProBNP',
            sample_type='plasma',
        )

        tr_file = TestResultList().get_last_result()
        results = self.result_dict(tr_file)
        self.logging.info("Results: {}".format(results))
        # results now contains item indexed by LCF assay name. In this LCF,
        # 'Range val 1' and 'Range val 2' contain the raw values from the channels
        # 'ThreshAvgRange' contains the average of those values, so check calculation here
        # 'ThreshAvgHS' contains an average of a different pair of channels, which we know will be 410 and 420
        # so we expect that result to be 415
        range_values = [results['Range val 1'], results['Range val 2']]
        # We expect that overall result is taken from range for this lot file
        assert sum(range_values)/len(range_values) == results['ThreshAvgRange'],\
            "Expected threshold block result to match average of range values"
        assert results['ThreshAvgRange'] == EXPECTED_RESULTS[0], \
            "Range quant threshold block result does not match expected value"

        # Check display value for 4th result for V5P2-SSYSREQ-17766
        assert tr_file.result_x_display_position(THRESHOLD_RESULT_BLOCKS[0]) != 0,\
            "Range quant thresh percent result display position not as expected"

        assert results['ThreshAvgHS'] == EXPECTED_RESULTS[1], \
            "HS quant threshold block result does not match expected value"
        assert tr_file.result_x_display_position(THRESHOLD_RESULT_BLOCKS[1]) == 0,\
            "HS quant thresh percent result display position not as expected"

        self.log_complete()
