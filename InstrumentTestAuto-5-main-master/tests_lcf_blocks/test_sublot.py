from framework.assay_general.constants import PLASMA_FILTER, NO_ERROR_CODE,  \
    LIQUID_CONTROL, ERROR_LOT_FILE_NO_CAL_CURVE
from framework.config.ui_strings import UI_STRINGS
from framework.immuno.base_test_crp import BaseTestCRP
from framework.test.base_constants import TEST_STEP


class TestSublot(BaseTestCRP):

    @classmethod
    def setup_class(cls, **kwargs):
        super(TestSublot, cls).setup_class(nfc_tag='lcf_errors/CRP_INTRA_LOT_CAL.lct')

    def test_sublot(self):
        # Automate V5P2-SSYSVRF-15955

        self.log_start("Sublot lane/row parameters check errors and correct curve select")

        self.logging.info(TEST_STEP + "Sublot 1 - PT Lane out of range, Row in range")

        self.override_strip_barcode(1234567, 500500)
        self.crp_setup_with_patient_details(sample='Plasma', ohct_filter=PLASMA_FILTER)
        verdict = self.run_crp_sequence(test_complete_with_error=True,
                                        expected_error_code=UI_STRINGS.ERROR_TEST_OPERATION_GUI)
        assert ERROR_LOT_FILE_NO_CAL_CURVE in verdict, "Expected No cal curve error"
        self.clear_error_and_complete_to_end()

        self.logging.info(TEST_STEP + "Sublot 2 - PT Lane out of range, Row out of range")

        self.override_strip_barcode(1234567, 615000)
        self.crp_setup_with_patient_details(sample='Plasma',
                                            ohct_filter=PLASMA_FILTER,
                                            log_in=False,
                                            scan_lot_file=False)
        verdict = self.run_crp_sequence(test_complete_with_error=True,
                                        expected_error_code=UI_STRINGS.ERROR_TEST_OPERATION_GUI)
        assert ERROR_LOT_FILE_NO_CAL_CURVE in verdict, "Expected No cal curve error"
        self.clear_error_and_complete_to_end()

        self.logging.info(TEST_STEP + "Sublot 3 - PT Lane in range, Row out of range")

        self.override_strip_barcode(1234567, 885000)
        self.crp_setup_with_patient_details(sample='Plasma',
                                            ohct_filter=PLASMA_FILTER,
                                            log_in=False,
                                            scan_lot_file=False)
        verdict = self.run_crp_sequence(test_complete_with_error=True,
                                        expected_error_code=UI_STRINGS.ERROR_TEST_OPERATION_GUI)
        assert ERROR_LOT_FILE_NO_CAL_CURVE in verdict, "Expected No cal curve error"
        self.clear_error_and_complete_to_end()

        self.logging.info(TEST_STEP + "Sublot 4 - PT select correct sublot range")

        self.override_strip_barcode(1234567, 845000)
        self.crp_setup_with_patient_details(sample='Plasma',
                                            ohct_filter=PLASMA_FILTER,
                                            log_in=False,
                                            scan_lot_file=False)
        self.run_crp_sequence()
        self.complete_to_end()
        results = self.get_results_from_last_tr()
        self.logging.info("Got result: {}".format(results))
        assert results[5] == '122.5'

        self.logging.info(TEST_STEP + "Sublot 5 - QC OK - no sublot")

        self.override_strip_barcode(1234567, 845000)
        self.qc_setup_crp_scheme1(ohct_filter=PLASMA_FILTER,
                                  log_in=False,
                                  scan_lot_file=False)
        verdict = self.run_crp_sequence(qc_test=True)
        self.complete_to_end()
        assert verdict, 'QC test failed to complete successfully'
        result = self._verify_sample_type_and_error_code(error_code_expected=NO_ERROR_CODE,
                                                         sample_type_expected=LIQUID_CONTROL)
        assert result, 'ERROR: Failed to verify Sample type and Error Code.'
        results = self.get_results_from_last_tr()
        self.logging.info("Got QC result: {}".format(results))
        assert results[5] == '125.0'

        self.log_complete()

