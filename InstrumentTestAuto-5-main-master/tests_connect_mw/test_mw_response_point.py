from __future__ import absolute_import
from framework.assay_general.TR_List import TestResultList
from framework.assay_general.constants import GENERAL_USER_PWD
from framework.immuno.base_test_immuno import ERROR_IMMUNO_PROCESSING
from framework.test.base_constants import TEST_START, TEST_COMPLETE, ASSERTION_ERROR, ASSAY_FUNCTION
from tests_connect_mw.base_test_middleware import BaseTestMiddleware


class TestMWResponsePoint(BaseTestMiddleware):
    """
    The instrument sends all test result data that is displayed on the test result screen to middleware.  This test
    uses TR REQUEST to print the Instrument's Response to "Test Result by Sequence Number" request by middleware
    (response defined in P0018-DOUT-00006), and verifies the expected values are present for new fields:
     * Assay Function
     * Full Control Lot Number
     * Indicated Decimal Value Text(populated for quantitative assay when comma decimal separator is set on Instrument)
    And existing fields:
     * Control Liquid Lot Number
     * Indicated Value Text
    """

    def test_mw_response_point(self):
        """ Indicated Decimal Value Text is populated for quantitative result when point decimal separator (default)
        is set on instrument,  otherwise it is not populated."""
        TEST_SCENARIOS = [
            {"LCF": "dry_lcf_lct/V13-DRY-HbA1c-inRange-UoM_1000005.lct",
             "Lot Num": "1000005",
             "QC Lot": "2025001010177783",
             "QC Results": [
                 {"Assay Function": ASSAY_FUNCTION["Control"],
                  "Indicated Result": "Valid", "Decimal Result": " \n"},
                 {"Assay Function": ASSAY_FUNCTION["Quantitative"],
                  "Indicated Result": "5.10", "Decimal Result": "5.10"}],
             "Patient Results": [
                 {"Assay Function": ASSAY_FUNCTION["Control"],
                  "Indicated Result": "Valid", "Decimal Result": " \n"},
                 {"Assay Function": ASSAY_FUNCTION["Quantitative"],
                  "Indicated Result": "5.26", "Decimal Result": "5.26"}],
             }, self.QUALITATIVE_SCENARIO
        ]

        self.logging.info(TEST_START + "Point decimal separator - data in result response to middleware matches expectation for LCF")
        self.sleep(600)  # lot file decryption error occurring if this test is run in the same job as others. this might fix?
        self.do_login(GENERAL_USER_PWD)

        for scenario in TEST_SCENARIOS:
            # Run QC test
            self.override_strip_barcode(scenario["Lot Num"])
            qc_verdict = self.execute_dry_lcf(
                error_condition=ERROR_IMMUNO_PROCESSING,
                log_in=False,
                lot_file=scenario["LCF"],
                scan_lot_file=True,
                assay="HbA1c",
                qc_lot_number=scenario["QC Lot"],
                script_timeout=150)
            assert qc_verdict, ASSERTION_ERROR + "QC test did not generate a result"

            # Get middleware response for QC test
            result_num = TestResultList().get_last_result_number()
            qc_measurements = self.get_result_response(result_num)
            self.logging.info("\n*** Overall Data\n{}".format(qc_measurements))

            # Verify middleware response for QC test
            assert self.FULL_QC_LOT_NUMBER_LBL + scenario["QC Lot"] in qc_measurements[0], \
                ASSERTION_ERROR + "Full QC lot number not as expected"

            self.check_legacy_qc_lot(scenario["QC Lot"], qc_measurements[0])

            self.verify_measurement_data(scenario["QC Results"], qc_measurements)

            # Run patient test
            patient_verdict = self.execute_dry_lcf(
                error_condition=ERROR_IMMUNO_PROCESSING,
                log_in=False,
                lot_file=scenario["LCF"],
                scan_lot_file=False,
                assay="hba1c",
                qc_lot_number=None,
                sample_type="capillary",
                script_timeout=150)
            assert patient_verdict, ASSERTION_ERROR + "Patient test did not generate a result"

            # Get middleware response for patient test
            result_num = TestResultList().get_last_result_number()
            patient_measurements = self.get_result_response(result_num)
            self.logging.info("\n*** Overall Data\n{}".format(patient_measurements))

            # Verify  middleware response for patient test
            assert self.FULL_QC_LOT_NUMBER_LBL + "0 " in patient_measurements[0], \
                ASSERTION_ERROR + "Full QC lot number not 0"

            self.verify_measurement_data(scenario["Patient Results"], patient_measurements)

        self.logging.info(TEST_COMPLETE + "Point decimal separator - data in result response to middleware matches expectation for LCF")
