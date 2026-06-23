'''
Created on 28 April 2020

@author: RH

Tests use of name and assay identification from lotfile

'''

from __future__ import absolute_import
from framework.test.nottest import nottest


from framework.assay_general.constants import LOT_FILE
from framework.assay_general.constants import WHOLE_BLOOD_FILTER
from framework.assay_general.Lot_File import LotFileFromDevice
from framework.assay_general.TR_List import TestResultList
from framework.assay_general.TR_File import TestResultFile
from framework.immuno.base_test_covid_sero import BaseTestCovidSero


setup_done = False

MIN_RESULT_BLOCK = 0
MAX_RESULT_BLOCK = 7

class TestLotfileContentInResults(BaseTestCovidSero):
    @classmethod
    def setup_class(cls):
        pass  # The normal setup procedure will be performed for every test
    
    @classmethod
    def teardown_class(cls):
        super(TestLotfileContentInResults, cls).teardown_class()
        

    def setup(self):
        """ Setup lot files on instrument.
        We use the same script file in each case. Need to paused between sending each file to ensure the operation is
        complete.
        """
        global setup_done
        if not setup_done:
            super(TestLotfileContentInResults, self).setup_class(nfc_tag='valid_covid_sero_tag_1000243.txt', nfc_fail_hard=False)
            super(TestLotfileContentInResults, self).setup()
            self.precondition_perform_covid_test()
            setup_done = True
            

    def teardown(self):
        """ Delete lot files from instrument.
        """
        pass
    

    def get_expected_names_from_lotfile(self):
        """Open lot file and read out names.
                """
        lf = LotFileFromDevice()
        lf.read_lot_file(wrapped_command="file lfopen {}".format(LOT_FILE))
        names = lf.assay_result_index_vs_names

        self.logging.info('Lotfile Names: {}'.format(names))

        return names
    

    def get_expected_assay_id_numbers_from_lotfile(self):
        """Open lot file and read out id numbers.
                """
        lf = LotFileFromDevice()
        lf.read_lot_file(wrapped_command="file lfopen {}".format(LOT_FILE))
        numbers = lf.assay_result_index_vs_identification_numbers

        self.logging.info('Lotfile Numbers: {}'.format(numbers))

        return numbers
    

    def get_assay_names_from_results_block(self, block_list):
        quant_assay_name_text_dict = {}
        tr_list = TestResultList().get_list_of_results()
        tr_list.sort(reverse=True)
        test_result_set = tr_list[0]

        tr_file = TestResultFile(test_result_set)

        for current_block in block_list:
            quant_assay_name_text = tr_file.result_x_assay_name(block_number=current_block)
            quant_assay_name_text_dict[str(current_block + 1)] = quant_assay_name_text

        self.logging.info('Results assayName: {}'.format(quant_assay_name_text_dict))

        return quant_assay_name_text_dict
    

    def get_assay_numbers_from_results_block(self, block_list):
        quant_assay_numbers_dict = {}
        tr_list = TestResultList().get_list_of_results()
        tr_list.sort(reverse=True)
        test_result_set = tr_list[0]

        tr_file = TestResultFile(test_result_set)

        for current_block in block_list:
            quant_assay_number = tr_file.result_x_assay_number(block_number=current_block)
            quant_assay_numbers_dict[str(current_block + 1)] = quant_assay_number

        self.logging.info('Results nAssayNumber: {}'.format(quant_assay_numbers_dict))

        return quant_assay_numbers_dict

    @nottest
    def precondition_perform_covid_test(self):
        self.logging.info('PRECONDITION: Perform COVID Serology test')

        self.covid_sero_setup_no_patient_details(sample='Capillary', ohct_filter=WHOLE_BLOOD_FILTER)

        verdict = self.run_covid_sequence()

        self.complete_to_end()

        assert verdict, 'COVID test failed to generate result'
        

    def test_Covid_Sero_result_contains_assay_identification(self):
        self.logging.info('*** Test Start: Verify Covid serology test result contains assay identification')

        self.logging.info('TEST STEP: Get expected and actual strings')
        expected_id_numbers_dict = self.get_expected_assay_id_numbers_from_lotfile()

        actual_id_numbers_dict = self.get_assay_numbers_from_results_block(list(range(MIN_RESULT_BLOCK, MAX_RESULT_BLOCK + 1)))

        self.logging.info('LOTFILE expected_id_numbers_dict: ' + str(expected_id_numbers_dict))
        self.logging.info('RESULTS actual_id_numbers_dict: ' + str(actual_id_numbers_dict))

        self.logging.info('TEST STEP: Compare actual test result content with expected from lotfile')
        assert actual_id_numbers_dict == expected_id_numbers_dict, 'FAIL: assay id numbers in results do not match expected from lotfile'

        self.logging.info('*** Test Complete: Verify Covid serology test result contains assay identification')
        

    def test_COVID_result_contains_assay_name(self):
        self.logging.info('*** Test Start: Verify Covid serology test result contains assay name')

        self.logging.info('TEST STEP: Get expected and actual strings')

        expected_names_dict = self.get_expected_names_from_lotfile()

        actual_names_dict = self.get_assay_names_from_results_block(list(range(MIN_RESULT_BLOCK, MAX_RESULT_BLOCK + 1)))

        self.logging.info('LOTFILE expected_names_dict: ' + str(expected_names_dict))
        self.logging.info('RESULTS actual_names_dict: ' + str(actual_names_dict))

        self.logging.info('TEST STEP: Compare actual test result content with expected from lotfile')
        assert actual_names_dict == expected_names_dict, 'FAIL: assay names in results do not match expected from lotfile'

        self.logging.info('*** Test Complete: Verify Covid serology test result contains assay name')

