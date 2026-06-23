from __future__ import absolute_import
from framework.assay_general.TR_List import TestResultList
from framework.assay_general.constants import BASE_LOT_NUMBER
from framework.immuno.base_test_immuno import BaseTestImmuno, ERROR_IMMUNO_PROCESSING
from framework.test.base_constants import TEST_START, TEST_COMPLETE, ASSERTION_ERROR

LOT_FILE = r"dry_lcfs/SubLotsFAKE243.lct"

class TestSubWholeLotCalibration(BaseTestImmuno):

    def test_sub_whole_lot_calibration(self):
        """
        Test that a lot file containing a mix of sub lot calibration curves and lot-wide calibration curves gives
        expected results for different strip numbers.
        Jama: V5P2-SSYSVRF-16137
        """
        self.logging.info(TEST_START +
                          "LCF containing sub lot cal curves & whole lot cal curves gives expected result for strip")

        # strip number, sample selection button position, expected assay results
        test_data = [
            (
                100001,
                'top',
                {0: 1.1,
                 1: 5.1},
            ),
            (
                200001,
                'top',
                {0: 2.1,
                 1: 5.1},
            ),
            (
                300001,
                'bottom',
                {0: 6.1,
                 1: 3.1},
            ),
            (
                400001,
                'bottom',
                {0: 6.1,
                 1: 4.1},
            )
        ]

        self.logging.info("*** Setup Start")
        self.overwrite_and_program_new_lot_file(lct_file_path=LOT_FILE)
        self.do_login_admin()
        self.settings_install_lcf(do_login=False)
        self.logging.info("*** Setup Complete")

        for strip, sample, exp_results in test_data:
            self.logging.info(TEST_START + "for strip {}".format(strip))
            self.override_strip_barcode(BASE_LOT_NUMBER, strip)
            assert self.execute_dry_lcf(error_condition=ERROR_IMMUNO_PROCESSING, scan_lot_file=False, log_in=False,
                                        lot_file=LOT_FILE, assay="generic2", sample_type=sample,
                                        script_timeout=150), "Result not generated"

            tr_file = TestResultList().get_last_result()
            self.logging.info("TEST RESULT = {}".format(tr_file._output_result_file_data))

            for idx, expected_result in exp_results.items():
                assay_result = float(tr_file.result_x_quantitative_standard_value_text(idx))
                self.logging.info("Assay {!s} result = {}".format(idx+1, assay_result))
                assert assay_result == expected_result, ASSERTION_ERROR + "Assay {!s} result {}, expected {}".format(
                    idx+1, assay_result, expected_result)

        self.logging.info(TEST_COMPLETE +
                          "LCF containing sub lot cal curves & whole lot cal curves gives expected result for strip")
