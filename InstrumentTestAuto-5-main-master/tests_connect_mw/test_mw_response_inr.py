from __future__ import absolute_import
from framework.assay_general.TR_List import TestResultList
from framework.assay_general.constants import WHOLE_BLOOD_FILTER, PLASMA_FILTER
from framework.inr.inr_constants import DIGIPOT_VALUES, LOWER_INR_TIMES
from framework.test.base_constants import TEST_START, TEST_COMPLETE, ASSERTION_ERROR, TEST_STEP, ASSAY_FUNCTION
from tests_connect_mw.base_test_middleware import BaseTestMiddleware


class TestMWResponseINR(BaseTestMiddleware):
    """
    The instrument sends all test result data that is displayed on the test result screen to middleware.  This test
    uses TR REQUEST to print the Instrument's Response to "Test Result by Sequence Number" request by middleware
    (response defined in P0018-DOUT-00006), and verifies the expected values are present for new fields:
     * Assay Function
     * Full QC lot number
     * Indicated Decimal Value
    """

    def test_mw_response_inr(self):
        self.logging.info(TEST_START + "Test data in INR result response to middleware matches expectation for LCF")

        # INR no longer accepts scheme 1 codes so use 221/222
        qc_lot = "2225050505000157"
        result = {
            "Assay Function": ASSAY_FUNCTION["Quantitative"],
            "Indicated Result": ">8,0"
        }
        result["Decimal Result"] = result["Indicated Result"].replace(',', '.')

        self.do_login_admin()
        self.set_decimal_separator("comma")

        self.logging.info(TEST_STEP + "Run INR QC test")
        self.qc_setup(log_in=False, scan_lot_file=True, lot_number=qc_lot)
        self.spike_found = False
        self.run_inr_sequence_with_ohct(
            DIGIPOT_VALUES,
            LOWER_INR_TIMES,
            PLASMA_FILTER,
        )
        self.complete_to_end()

        # Get middleware response for QC test
        result_num = TestResultList().get_last_result_number()
        qc_measurements = self.get_result_response(result_num)
        self.logging.info("\n*** Overall Data\n{}".format(qc_measurements))

        # Verify middleware response for QC test
        assert self.FULL_QC_LOT_NUMBER_LBL + qc_lot in qc_measurements[0], \
            ASSERTION_ERROR + "Full QC lot number not as expected"

        self.check_legacy_qc_lot(qc_lot, qc_measurements[0])

        self.verify_measurement_data([result], qc_measurements)


        self.logging.info(TEST_STEP + "Run INR patient test")
        self.inr_setup_no_patient(log_in=False,
                                  scan_lot_file=False)
        self.spike_found = False
        self.run_inr_sequence_with_ohct(
            DIGIPOT_VALUES,
            LOWER_INR_TIMES,
            WHOLE_BLOOD_FILTER
        )
        self.complete_to_end()

        # Get middleware response for patient test
        result_num = TestResultList().get_last_result_number()
        patient_measurements = self.get_result_response(result_num)
        self.logging.info("\n*** Overall Data\n{}".format(patient_measurements))

        # Verify  middleware response for patient test
        assert self.FULL_QC_LOT_NUMBER_LBL + qc_lot not in patient_measurements[0], \
            ASSERTION_ERROR + "Full QC lot number unexpectedly found"


        self.verify_measurement_data([result], patient_measurements)

        self.logging.info(TEST_COMPLETE + "Test data in INR result response to middleware matches expectation for LCF")
