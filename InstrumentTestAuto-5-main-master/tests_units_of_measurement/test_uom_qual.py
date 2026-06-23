'''
Author: DKN

This test is covered by V5P2-SSYSVRF-16013

Testing requirements V5P2-SSYSREQ-17738 and V5P2-SSYSREQ-16111
'''

from __future__ import absolute_import
from framework.assay_general.constants import MINIMAL_PAUSE
from framework.immuno.base_test_covid_antigen import BaseTestCovidAnti


class TestUOMQual(BaseTestCovidAnti):


    def setup(self):
        '''Always run at the start of each test'''
        self.setup_class()
        super(TestUOMQual, self).setup()


    def teardown(self):
        ''' Delete lot files from instrument. '''
        self.teardown_class()


    def test_qualitative_assay_indicated_texts(self):

        self.logging.info('*** Test Start: UOM Qualitative indicated unit and value text')

        self.settings_install_lcf()

        self.sleep(MINIMAL_PAUSE)
        
        self.logging.info('Powering off UUT')
        self.power_off_uut()
        self.sleep(30)
        self.logging.info('Powering on UUT')
        self.power_on_uut()

        self.sleep(MINIMAL_PAUSE)

        self.covid_antigen_setup_no_patient_details(sample='Nasal', scan_lot_file=False)

        verdict = self.run_covid_antigen_sequence()

        self.complete_to_end()

        assert verdict, 'COVID failed to generate result - Check if QOS is negative.'

      
        displayed_units_0 = self.get_qualitative_result_units_from_tr(block_number=0)
        displayed_units_1 = self.get_qualitative_result_units_from_tr(block_number=1)
        displayed_units_2 = self.get_qualitative_result_units_from_tr(block_number=2)
        displayed_units_3 = self.get_qualitative_result_units_from_tr(block_number=3)
        displayed_units_4 = self.get_qualitative_result_units_from_tr(block_number=4)

        displayed_units = []
        displayed_units.append(displayed_units_0)
        displayed_units.append(displayed_units_1)
        displayed_units.append(displayed_units_2)
        displayed_units.append(displayed_units_3)
        displayed_units.append(displayed_units_4)
        
        self.logging.debug("displayed_units: {}".format(displayed_units))

        for index, result_info in enumerate(displayed_units):
            quantitativeStandardValueText = result_info["quantitativeStandardValueText"]
            quantitativeStandardUnitsText = result_info["quantitativeStandardUnitsText"]
            indicatedValueText = result_info["indicatedValueText"]
            indicatedUnitsText = result_info["indicatedUnitsText"]
            qualitativeresulttext = result_info["qualitativeresulttext"]


            if qualitativeresulttext == '':
                assert indicatedValueText == quantitativeStandardValueText, "Value texts don't match in result {}".format(index)
            else:
                assert indicatedValueText == qualitativeresulttext, "Value texts don't match in result {}".format(index)

            assert quantitativeStandardUnitsText == indicatedUnitsText, "Unit texts don't match in result {}".format(index)

            if index == 5:
                assert indicatedUnitsText == '', "FAIL: Result block 4 indicatedUnitsText is not empty"


        self.logging.info('*** Test Complete: UOM Qualitative indicated unit and value text')
