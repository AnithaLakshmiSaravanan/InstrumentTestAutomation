"""
Test to check a quantitative assay without any units
@Author: DKN

"""

from __future__ import absolute_import

from framework.assay_general.base_test_general import BaseTestGeneral

DDIMER_NO_UNITS = 'dry_lcf_lct/Ddimer_5000999_UOM_no_units.lct'
class TestUOMQuantNoUnits(BaseTestGeneral):

    def test_ddimer_no_units(self):
        """
        V5P2-SSYSVRF-16043
        Given a quantitative assay without units
        When a patient test completes
        Then measurement blocks 'Indicated Units Text' field is empty
        """
        self.log_start('UOM Quantitative indicated unit text with no units')

        self.do_login_user()
        self.run_dry_patient_test(test_type='ddimer', sample_type='plasma', strip_lot='5000999', lot_file=DDIMER_NO_UNITS)

        displayed_units_block_1 = self.get_units_of_measurement_from_tr(block_number=1)
        displayed_units = [displayed_units_block_1]

        for index, result_info in enumerate(displayed_units):
            quantitativeStandardValueText = result_info["quantitativeStandardValueText"]
            quantitativeStandardUnitsText = result_info["quantitativeStandardUnitsText"]
            indicatedValueText = result_info["indicatedValueText"]
            indicatedUnitsText = result_info["indicatedUnitsText"]

            assert indicatedValueText == quantitativeStandardValueText, "Value texts don't match in result {}".format(index)

            assert quantitativeStandardUnitsText == indicatedUnitsText, "Unit texts don't match in result {}".format(index)

            if index == 1:
                assert indicatedUnitsText == '', "FAIL: Result block {} indicatedUnitsText is not empty".format(index)

        self.log_complete()
