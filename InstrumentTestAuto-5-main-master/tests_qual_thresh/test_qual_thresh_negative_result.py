from __future__ import absolute_import
from framework.assay_general.constants import WHOLE_BLOOD_FILTER
from framework.immuno.base_test_covid_sero import BaseTestCovidSero
from framework.immuno.immuno_constants import (COVID_NEGATIVE, SARS_CoV2_S1_S1,
                                               SARS_CoV2_Ab, AOS)


class TestQualThreshNegative(BaseTestCovidSero):


    def test_qual_thresh_capillary_negative_zone_1(self):
        """Qualitative threshold simulated system test.

        Given the Qualitative Assay Threshold Parameters block in the LCF sets High Limit and Low Limit
        And the corresponding Qualitative Result Parameters block defines the Zone 1 text as "NEGATIVE -"
        When the corresponding result value is less than the Low Limit
        Then the result is "NEGATIVE -"

        """

        self.log_start('Qualitative threshold simulated system test - Verifying negative capillary result - Zone 1.')

        self.covid_sero_setup_no_patient_details(sample='Capillary', ohct_filter=WHOLE_BLOOD_FILTER)

        verdict = self.run_covid_sequence(positive=False)

        self.complete_to_end()

        assert verdict, 'COVID failed to generate result - Check if QOS is negative.'

        assay_name_2, assay_name_6, assay_name_7, result_2, result_6, result_7 = self.get_covid_sero_qualitative_result_from_TR()

        error_template = "ERROR: Assay name is {1} should be {0} and result is {2} should be NEGATIVE."

        assert (assay_name_2 == SARS_CoV2_S1_S1 and result_2 == COVID_NEGATIVE), error_template.format(
            SARS_CoV2_S1_S1, assay_name_2, result_2)

        assert (assay_name_6 == SARS_CoV2_Ab and result_6 == COVID_NEGATIVE), error_template.format(
            SARS_CoV2_Ab, assay_name_6, result_6)

        assert (assay_name_7 == AOS and result_7 == COVID_NEGATIVE), error_template.format(
            AOS, assay_name_7, result_7)

        self.log_complete()
