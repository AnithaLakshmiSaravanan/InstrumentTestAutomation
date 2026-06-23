# "Test Result by Sequence Number" request's response fields (all but Indicated value added in M2.10)
from __future__ import absolute_import
import re

from framework.application.application import test_result_request
from framework.immuno.immuno_constants import ERROR
from framework.inr.base_test_inr import BaseTestInr
from framework.test.base_constants import ASSAY_FUNCTION, ASSERTION_ERROR


class BaseTestMiddleware(BaseTestInr):
    FULL_QC_LOT_NUMBER_LBL = "Full Control Lot Number: "
    ASSAY_FUNCTION_LBL = "Assay Function: "
    INDICATED_VALUE_LBL = "Indicated Value Text: "
    DECIMAL_VALUE_LBL = "Indicated Decimal Value Text: "
    QC_LOT_NUMBER_LBL = "Control Liquid Lot Number: "

    QUALITATIVE_SCENARIO = {
        "LCF": "dry_lcf_lct/V11-DRY-SARS-CoV-2-Ag-Ultra-Positive.lct",
        "Lot Num": "7777777",
        "Test Type": "HbA1c",
        # Ideally this should be SARS-CoV-2 Ag Ultra and use Nasal Swab sample type (only one sample type present in LCF) but would need to add sample map.
        "QC Lot": "1008888888000122",
        "QC Results": [
            {"Assay Function": ASSAY_FUNCTION["Qualitative"],
             "Indicated Result": "POSITIVE +", "Decimal Result": " \n"}, ],
        "Patient Results": [
            {"Assay Function": ASSAY_FUNCTION["Qualitative"],
             "Indicated Result": "POSITIVE +", "Decimal Result": " \n"}]
    }

    @classmethod
    def check_legacy_qc_lot(cls, full_qc_lot, result):
        full_qc_lot = full_qc_lot.replace('-', '')

        if full_qc_lot[0] == "1":  # Indicates scheme 1 lot number
            legacy_qc_lot = full_qc_lot[3:10]  # QC lot part of scheme 1 is digits 4-10
        else:  # Assume scheme 2
            legacy_qc_lot = full_qc_lot[11:14]  # QC lot part of scheme 2 is digits 12-14

        return cls.QC_LOT_NUMBER_LBL + legacy_qc_lot in result

    @classmethod
    def verify_measurement_data(cls, expected_results, actual_results):
        i = 1
        for result in expected_results:
            assert cls.INDICATED_VALUE_LBL + result["Indicated Result"] in actual_results[i], \
                ASSERTION_ERROR + "Indicated (comma) result {} not as expected".format(i)

            assert cls.DECIMAL_VALUE_LBL + result["Decimal Result"] in actual_results[i], \
                ASSERTION_ERROR + "Decimal (point) result {} not as expected".format(i)

            assert cls.ASSAY_FUNCTION_LBL + result["Assay Function"] in actual_results[i], \
                ASSERTION_ERROR + "Assay function {} not as expected".format(i)
            i += 1

    def get_result_response(self, result_num):
        """
        Return the response the instrument gives to a "Test Result by Sequence Number" request (by middleware)
        @param result_num: Test sequence number of the test result to get the middleware response for
        @return: Overall result response, and first 2 measurements/results data. Instrument can offload up to 6
                 measurements/results.
        """
        serOut = self.wait_for_serial_output("RSP:{TYPE:TR, STATUS:OK_STATUS",
                                             wrapped_command=test_result_request(result_num),
                                             error_condition=ERROR)
        result_sections = serOut.split('\n \n- ')

        measurements = []
        pattern = re.compile(r'MEASUREMENTS|MEASUREMENT 1|MEASUREMENT 2')

        for section in result_sections:
            if pattern.search(section):
                measurements.append(section)

        return measurements
