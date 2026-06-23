"""

Test to verify the units specified in the LCF are used in the result summary
@Author: DKN

"""

from __future__ import absolute_import

from framework.assay_general.base_test_general import BaseTestGeneral

UOM_LCF = 'dry_lcf_lct/Ddimer_5000123_UOM_mock.lct'

class TestIndicatedValueUnits(BaseTestGeneral):

    @classmethod
    def setup_class(cls, **kwargs):
        super(TestIndicatedValueUnits, cls).setup_class()
        cls.do_login_user()


    def test_alternate_units_text(self):
        """
        V5P2-SSYSREQ-17736
        V5P2-SSYSVRF-16010
        Given a quantitative assay
        And alternate units are selected to be displayed
        When a patient test completes
        Then measurement blocks 'Indicated Units Text' field is populated with the selected alternate unit
        """

        self.log_start('Test Indicated Units Text')
        self.run_dry_patient_test(test_type='ddimer', sample_type='plasma', strip_lot='5000123', lot_file=UOM_LCF)

        displayed_units_block_2 = self.get_units_of_measurement_from_tr(block_number=2)
        displayed_units_block_3 = self.get_units_of_measurement_from_tr(block_number=3)
        displayed_units = [displayed_units_block_2, displayed_units_block_3]

        expected_units = self.get_units_from_lot_file_with_lot_number(assay_number='3', lot_number='5000123',
                                                                      displayed=True)

        for index, result_info in enumerate(displayed_units):
            lot_info = expected_units[index]
            tr_unit = result_info["indicatedUnitsText"]
            tr_deafult_unit = result_info["quantitativeStandardUnitsText"]
            lcf_unit = lot_info["unitsTextString"]
            assert tr_unit == lcf_unit, "FAIL: Mismatch between lot file and result file units"
            if lot_info["unitNumber"] is not '1':
                assert tr_unit != tr_deafult_unit, "FAIL: units match"
            else:
                assert tr_unit == tr_deafult_unit, "FAIL: Unit's don't match"

        self.log_complete()


    def test_alternate_value_text(self):
        """
        V5P2-SSYSREQ-17740
        V5P2-SSYSVRF-16011
        Given a quantitative assay
        And alternate units are selected to be displayed
        When a patient test completes
        Then measurement blocks 'Indicated Value Text' field is populated with the calculated indicated result text
        """
        self.log_start('Test Indicated Value Text')
        self.run_dry_patient_test(test_type='ddimer', sample_type='plasma', strip_lot='5000123')

        displayed_units_block_2 = self.get_units_of_measurement_from_tr(block_number=2)
        displayed_units_block_3 = self.get_units_of_measurement_from_tr(block_number=3)
        displayed_units = [displayed_units_block_2, displayed_units_block_3]

        expected_units = self.get_units_from_lot_file_with_lot_number(assay_number='3', lot_number='5000123',
                                                                      displayed=True)

        for index, result_info in enumerate(displayed_units):
            lot_info = expected_units[index]
            tr_unit = result_info["indicatedUnitsText"]
            tr_value = result_info["indicatedValueText"]
            tr_deafult_value = result_info["quantitativeStandardValueText"]
            lcf_unit = lot_info["unitsTextString"]

            assert tr_unit == lcf_unit, "FAIL: Mismatch between lot file and result file units"

            base_result = tr_deafult_value.replace('<', '').replace('>', '')
            calculated_result = (float(base_result)*float(lot_info['multiplierFromBaseUnit'])) + float(lot_info['offsetFromBaseUnit'])
            result_rounding = int(lot_info['noSignificantDigits'])
            result_figures = int(lot_info['noDecimals'])
            rounded_result = round(calculated_result, result_rounding)
            formater = ".{}f".format(result_figures)
            formated_result = format(rounded_result, formater)

            assert formated_result == base_result, "FAIL: Results do not match."
            assert formated_result in tr_value, "FAIL: Indicated Value Text does not contain test calculated value"

        self.log_complete()


    def test_quantitative_indicated_unit_text(self):
        """
        V5P2-SSYSREQ-16112
        V5P2-SSYSVRF-16012
        Given a quantitative assay
        And alternate units are selected to be displayed
        When a patient test completes
        Then measurement blocks 'Indicated Units Text' field is populated with the unit string from the lot calibration file.
        """
        self.log_start('Test Indicated Units Text')
        self.run_dry_patient_test(test_type='ddimer', sample_type='plasma', strip_lot='5000123')

        displayed_units_block_2 = self.get_units_of_measurement_from_tr(block_number=2)
        displayed_units_block_3 = self.get_units_of_measurement_from_tr(block_number=3)
        displayed_units = [displayed_units_block_2, displayed_units_block_3]

        expected_units = self.get_units_from_lot_file_with_lot_number(assay_number='3', lot_number='5000123',
                                                                      displayed=True)

        for index, result_info in enumerate(displayed_units):
            lot_info = expected_units[index]
            tr_unit = result_info["indicatedUnitsText"]
            tr_value = result_info["indicatedValueText"]
            tr_deafult_value = result_info["quantitativeStandardValueText"]
            lcf_unit = lot_info["unitsTextString"]

            assert tr_unit == lcf_unit, "FAIL: Mismatch between lot file and result file units"

            base_result = tr_deafult_value.replace('<', '').replace('>', '')
            calculated_result = (float(base_result)*float(lot_info['multiplierFromBaseUnit'])) + float(lot_info['offsetFromBaseUnit'])
            result_rounding = int(lot_info['noSignificantDigits'])
            result_figures = int(lot_info['noDecimals'])
            rounded_result = round(calculated_result, result_rounding)
            formater = ".{}f".format(result_figures)
            formated_result = format(rounded_result, formater)

            assert formated_result == base_result, "FAIL: Results do not match"
            assert formated_result in tr_value, "FAIL: Indicated Value Text does not contain test calculated value"
        
        self.log_complete()
