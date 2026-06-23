'''
Created on 6th July 2020

@author: LM

'''

from __future__ import absolute_import
from framework.assay_general.constants import WHOLE_BLOOD_FILTER, ERROR_PT_CLOT_SPIKE_FOUND_CODE
from framework.assay_general.TR_List import TestResultList
from framework.assay_general.TR_File import TestResultFile
from framework.config.ui_strings import UI_STRINGS
from framework.inr.inr_constants import (DIGIPOT_VALUES_SPIKE, LOWER_INR_TIMES_SPIKE,
                                         DIGIPOT_VALUES_SPIKE_AVERAGE, LOWER_INR_TIMES_SPIKE_AVERAGE)
from framework.inr.calculations import BaseTestCalculations

class TestCTSpike(BaseTestCalculations):

    @classmethod
    def setup_class(cls):
        pass  # The normal setup procedure will be performed for every test


    @classmethod
    def teardown_class(cls):
        pass  # the normal teardown procedure will be performed for every test
    
    
    def setup(self):
        super(TestCTSpike, self).setup_class()
        super(TestCTSpike, self).setup()


    def teardown(self):
        super(TestCTSpike, self).teardown_class()


    @staticmethod
    def _verify_test_error_code():
        """ Verifies the test error code in the test result file
            :return: true if the test error code is that expected
        """

        tr_list = TestResultList().get_list_of_results()
        tr_list.sort(reverse=True)
        test_result_set = tr_list[0]
        tr_file = TestResultFile(test_result_set)
        error_found = False
        
        if tr_file is not None and tr_file.tst_error_code == ERROR_PT_CLOT_SPIKE_FOUND_CODE:
            BaseTestCalculations.logging.info('Test Error Code found in the test result file is: {}'.format(tr_file.tst_error_code))
            error_found = True
        else:
            BaseTestCalculations.logging.info('None or incorrect test error code found in the test result file')

        return error_found


    def test_INR_assay_calculations_verifications_spike_above_max(self):
        '''INR Simulated Test, Verifying Clot Time calculations
        This test steps through the INR process to the point of getting 
        a result on screen and verifies that the calculations of the clot time and INR are correct.
        In this case the calculations verify that a spike is correctly detected when the clot amplitude
        is above a pre-defined threshold.
 
        '''
 
        self.logging.info(
            '*** Test Start: Test INR calculations test - spike error case above amplitude threshold')
        
        self.inr_setup_no_patient()
        
        verdict = self.run_inr_sequence_with_ohct( DIGIPOT_VALUES_SPIKE,
                                                   LOWER_INR_TIMES_SPIKE,
                                                   WHOLE_BLOOD_FILTER,
                                                   expect_spike=True)
        
        assert self.wait_for_serial_output(UI_STRINGS.ERROR_TEST_OPERATION_GUI, timeout=60), 'GUI ERROR not detected'
         
        self.clear_error_and_complete_to_end()
        
        assert not verdict, 'INR was expected to cause a Spike but passed'
           
        test_error_code = self._verify_test_error_code()
    
        assert test_error_code, 'ERROR: Incorrect or no error code in Test Results'
          
        result = self.verify_calculations(clotTime_only=False, expect_spike=True)
          
        assert result, 'Failed to calculate Clot Time/INR value'
         
        self.logging.info(
            '*** Test Complete: Test INR calculations test - spike error case above amplitude threshold')


    def test_INR_assay_calculations_verifications_spike_above_average(self):
        '''INR Simulated  Test, Verifying Clot Time calculations
        This test steps through the INR process to the point of getting 
        a result on screen and verifies if the calculations of the clot time and INR are correct.
        In this case the calculations verify that a spike is correctly detected when the clot amplitude
        is acceptable as a clot signal amplitude but is above twice the average on the 5 preceding amplitudes
        above baseline is .

        '''
  
        self.logging.info(
            '*** Test Start: Test INR calculations test - spike error case above average threshold')
         
        self.inr_setup_no_patient()
        
        verdict = self.run_inr_sequence_with_ohct( DIGIPOT_VALUES_SPIKE_AVERAGE,
                                                   LOWER_INR_TIMES_SPIKE_AVERAGE,
                                                   WHOLE_BLOOD_FILTER,
                                                   expect_spike=True)
  
        assert self.wait_for_serial_output(UI_STRINGS.ERROR_TEST_OPERATION_GUI, timeout=60), 'GUI ERROR not detected'
          
        self.clear_error_and_complete_to_end()
        
        assert not verdict, 'INR was expected to cause a Spike but passed'
            
        test_error_code = self._verify_test_error_code()
     
        assert test_error_code, 'ERROR: Incorrect or no error code in Test Results'
           
        result = self.verify_calculations(clotTime_only=False, expect_spike=True, average=True)
           
        assert result, 'Failed to calculate Clot Time/INR value'
          
        self.logging.info(
            '*** Test Complete: Test INR calculations test - spike error case above average threshold')
