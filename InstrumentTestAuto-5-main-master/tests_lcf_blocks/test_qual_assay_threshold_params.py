import re

from framework.assay_general.TR_List import TestResultList
from framework.assay_general.base_test_general import BaseTestGeneral
from framework.test.base_constants import ASSERTION_ERROR, OK_STATUS


class TestQualAssayThresholdParams(BaseTestGeneral):
    # Automating V5P2-SSYSVRF-16736
    @classmethod
    def setup_class(cls, **kwargs):
        super(TestQualAssayThresholdParams, cls).setup_class()

        cls.do_login_user()
        cls.wait_for_serial_output(OK_STATUS, wrapped_command="FILE ENABLE_LOT_DEBUG_PRINT 1")

    def test_qual_assay_threshold_params(self):
        """
        This test uses a special lot file (based on SARS-CoV-2 Ag) which names the results we're interested in
        as 'Assay 1' and 'Assay 5'. These assays each have a Qualitative Assay Threshold Parameters block. This block
        dictates which zone text (defined in Qualitative Result Parameters block) is used for the result.
         - Zone 1 if result is under the low limit,
         - Zone 2 if it's between the low and high limit,
         - Zone 3 if it's above the high limit.
        See S-RD-DOUT-00293 Instrument Measurement Thread Design Description – Lot File Processing Module

        Additionally, this lot file doesn't define any Qualitative Result Parameters – Thresholding With Percentage Check
        blocks, so this test proves the result and assay indices correspond 1 to 1.

        Assay 1 has its result set in the lot script to be 5300. The Low Limit set in the Qualitative Assay Threshold
        Parameters block is 5500, therefore we expect Assay 1 result to be "A1 Zone 1"

        Assay 5 has its result set by the cal curve to be 8000. The Low Limit and High Limits are 836 and 1000000, so
        we expect Assay 5 result to be "A5 Zone 2"
        """
        self.log_start("Qualitative Assay Threshold Parameters block limits apply to specified assay")
        ASSAY_PATTERN = (r"LOT_ID_QUALITATIVE_ASSAY_THRESH_PARAMS\s*LOG:\s+assayIndex:{}"
                         r"\s*LOG:\s+highLimit:(\d+\.\d+)\s*LOG:\s+lowLimit:(\d+\.\d+)")

        assay1_ex_limits = ('90000.000000', '5500.000000')  # High limit, low limit
        assay5_ex_limits = ('1000000.000000', '836.000000')

        assay1_ex_result = "A1 Zone 1"
        assay5_ex_result = "A5 Zone 2"

        re_assay1 = re.compile(ASSAY_PATTERN.format(1), re.DOTALL)  # DOTALL Allows '.' to match newline characters
        re_assay5 = re.compile(ASSAY_PATTERN.format(5), re.DOTALL)


        test_log = self.run_dry_patient_test(lot_file="dry_lcf_lct/covid_ag_qual_ass_thresh_params.lct",
                                             test_type="covidanti",
                                             sample_type="nasal",
                                             strip_lot=1234567
                                             )

        self.logging.info(f"*** Test log: {test_log}\n*** End log")

        assay1_matches = re_assay1.search(test_log)
        assay5_matches = re_assay5.search(test_log)

        assert assay1_matches, f"{ASSERTION_ERROR} Assay 1's threshold limits not found in log"
        assert assay5_matches, f"{ASSERTION_ERROR} Assay 5's threshold limits not found in log"

        assert assay1_ex_limits[0] == assay1_matches.group(1), \
            f"{ASSERTION_ERROR} expected {assay1_ex_limits[0]}, got {assay1_matches.group(1)}"
        assert assay1_ex_limits[1] == assay1_matches.group(2), \
            f"{ASSERTION_ERROR} expected {assay1_ex_limits[1]}, got {assay1_matches.group(2)}"

        assert assay5_ex_limits[0] == assay5_matches.group(1), \
            f"{ASSERTION_ERROR} expected {assay5_ex_limits[0]}, got {assay5_matches.group(1)}"
        assert assay5_ex_limits[1] == assay5_matches.group(2), \
            f"{ASSERTION_ERROR} expected {assay5_ex_limits[1]}, got {assay5_matches.group(2)}"

        tr_file = TestResultList().get_last_result()

        assert tr_file.result_x_assay_name(0) == "Assay 1", "Assay 1 name not as expected from result idx 0"
        assert tr_file.result_x_indicated_value_text(0) == assay1_ex_result, \
            f"{ASSERTION_ERROR} Assay 1 expected {assay1_ex_result}, got {tr_file.result_x_indicated_value_text(0)}"

        assert tr_file.result_x_assay_name(4) == "Assay 5", "Assay 5 name not as expected from result idx 4"
        assert tr_file.result_x_indicated_value_text(4) == assay5_ex_result, \
            f"{ASSERTION_ERROR} Assay 5 expected {assay5_ex_result}, got {tr_file.result_x_indicated_value_text(4)}"

        self.log_complete()
