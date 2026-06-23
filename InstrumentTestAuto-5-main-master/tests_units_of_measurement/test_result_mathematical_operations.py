'''
Created 22 June 2023

@author: DKN

Jama object: V5P2-SSYSVRF-15968
Work in progress, modified to pass pylint
'''

from __future__ import absolute_import
from framework.assay_general.constants import PLASMA_FILTER, MINIMAL_PAUSE
from framework.immuno.base_test_ddimer import BaseTestDDimer

DDIMER_FILE = 'ddimer_binaries/DDimer_1000143_math_ops.bin'
DDIMER_FILE_0 = 'ddimer_binaries/DDimer_1000143_uom_mock_file0.bin'


class TestResultMathematicalOperations(BaseTestDDimer):

    def setup(self):
        '''Always run at the start of each test'''
        self.setup_class()
        super(TestResultMathematicalOperations, self).setup()

    @classmethod
    def teardown_class(cls):
        pass  # the normal teardown procedure will be performed for every test

    def teardown(self):
        """ Delete lot files from instrument.
        """
        super(TestResultMathematicalOperations, self).teardown_class()

    def test_result_mathematical_operations_patient_test(self):
        '''
        Given a unit of measure LCT file
        When a patient test completes
        Then the correct mathematical operations are carried out
        '''

        self.logging.info('*** Test Start: Mathematical Operations Test')
        assert self.overwrite_and_program_new_lot_file(DDIMER_FILE_0,
                                                       DDIMER_FILE), 'Error programming new tag.'

        self.settings_install_lcf(assay_first_load=True)

        self.sleep(MINIMAL_PAUSE)

        self.override_strip_barcode('1000143')

        self.ddimer_setup_no_patient_details(ohct_filter=PLASMA_FILTER, scan_lot_file=False)

        verdict = self.run_ddimer_sequence()

        self.complete_to_end()

        assert verdict, 'FAIL: DDIMER failed to generate result - Check if QOS is negative.'

        raw_result = self.get_final_ddimer_result_from_TR()
        self.logging.info("Raw signal: {}".format(raw_result))

        math_oper = self.get_mathematical_operators_and_limits_from_lot_file_for_result_index(result_index_number="3",
                                                                                              lot_number="1000143")

        significant_figure_result = round(float(raw_result), int(math_oper['significant_figures']))
        self.logging.debug("significant_figure_result: {}".format(significant_figure_result))
        formater = ".{}f".format(int(math_oper['decimals']))
        calculated_result = float(format(significant_figure_result, formater))
        self.logging.debug("Calculated result: {}".format(calculated_result))

        minAnalyticalUnits = float(math_oper['min_analytical_units'])
        maxAnalyticalUnits = float(math_oper['max_analytical_units'])

        if calculated_result < minAnalyticalUnits:
            self.logging.debug("Result is less than minAnalyticalUnits")
            replace_value = format(minAnalyticalUnits, formater)
            calculated_result = "<{}".format(replace_value)
        elif calculated_result > maxAnalyticalUnits:
            self.logging.debug("Result is greater than maxAnalyticalUnits")
            replace_value = format(maxAnalyticalUnits, formater)
            calculated_result = ">{}".format(replace_value)

        displayed_units_block_2 = self.get_units_of_measurement_from_tr(block_number=2)
        displayed_units_block_3 = self.get_units_of_measurement_from_tr(block_number=3)
        displayed_units = []
        displayed_units.append(displayed_units_block_2)
        displayed_units.append(displayed_units_block_3)

        self.logging.debug("Displayed units: {}".format(displayed_units))

        tr_value = float(displayed_units_block_2["indicatedValueText"])

        assert calculated_result == tr_value, "FAIL, results don't match. Calculated: {}, tr value: {}".format(
            calculated_result, tr_value)

        expected_units = self.get_units_from_lot_file_with_lot_number(assay_number='3', lot_number='1000143',
                                                                      displayed=True)
        self.logging.debug("Expected units: {}".format(expected_units))

        for index, result_info in enumerate(displayed_units):
            lot_info = expected_units[index]
            tr_unit = result_info["indicatedUnitsText"]
            tr_value = result_info["indicatedValueText"]
            tr_deafult_unit = result_info["quantitativeStandardUnitsText"]
            tr_deafult_value = result_info["quantitativeStandardValueText"]
            lcf_unit = lot_info["unitsTextString"]

            self.logging.info(
                "tr_unit {}, tr_value {}, tr_deafult_unit {}, tr_deafult_value {}, lcf_unit {}".format(tr_unit,
                                                                                                       tr_value,
                                                                                                       tr_deafult_unit,
                                                                                                       tr_deafult_value,
                                                                                                       lcf_unit))
            assert tr_unit == lcf_unit, "FAIL: Mismatch between lot file and result file units"

            if (lcf_unit != tr_deafult_unit):
                base_result = raw_result
                calculated_unit_result = (float(base_result) * float(lot_info['multiplierFromBaseUnit'])) + float(
                    lot_info['offsetFromBaseUnit'])
                self.logging.debug("calculated_unit_result: {}".format(calculated_unit_result))
                result_figures = int(lot_info['noSignificantDigits'])
                result_decimals = int(lot_info['noDecimals'])
                rounded_result = round(calculated_unit_result, result_figures)
                formater = ".{}f".format(result_decimals)
                formated_result = format(rounded_result, formater)
                self.logging.debug("Formated result: {}".format(formated_result))
                assert formated_result == tr_value, "FAIL: Indicated Value Text does not contain test calculated value.TR value: {}, calculated value: {}".format(
                    formated_result, tr_value)
            else:
                assert tr_deafult_value == tr_value, "FAIL: indicatedValueText and  quantitativeStandardValueText do not match"
                assert float(lot_info['multiplierFromBaseUnit']) == 1, "FAIL: multiplierFromBaseUnit is not 1"
                assert float(lot_info['offsetFromBaseUnit']) == 0, "FAIL: offsetFromBaseUnit is not 0"

        self.logging.info('*** Test Complete: Mathematical Operations Test')

    def get_mathematical_operators_and_limits_from_lot_file_for_result_index(self, result_index_number, lot_number):
        # Todo, dummy added to allow pylint to pass
        return {}
