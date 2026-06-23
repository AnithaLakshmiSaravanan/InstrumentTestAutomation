'''
Created on 13th May 2020

This test verifies that the software correctly handles breach detection situations.

@author: LM

'''

from __future__ import absolute_import
from framework.assay_general.constants import  (ERROR_BREACH, ERROR_FLUID_CHANNEL_FLUID_FRONT,
                                                WHOLE_BLOOD_FILTER)
from framework.inr.base_test_inr import BaseTestInr
from framework.assay_general.TR_List import TestResultList
from framework.assay_general.TR_File import TestResultFile
from framework.inr.inr_constants import LOWER_INR_TIMES, DIGIPOT_VALUES

class TestInrBreach(BaseTestInr):

    @classmethod
    def setup_class(cls):
        pass  # The normal setup procedure will be performed for every test

    @classmethod
    def teardown_class(cls):
        pass  # the normal teardown procedure will be performed for every test

    def setup(self):

        super(TestInrBreach, self).setup_class()
        super(TestInrBreach, self).setup()

    def teardown(self):

        super(TestInrBreach, self).teardown_class()


    def _verify_test_error_code(self):
        """ A test result file contains error code if test fails.
            :return: true if test error code is 
        """
  
        tr_list = TestResultList().get_list_of_results()
        tr_list.sort(reverse=True)
        test_result_set = tr_list[0]
  
        tr_file = TestResultFile(test_result_set)
 
        return tr_file.tst_error_code == int(ERROR_FLUID_CHANNEL_FLUID_FRONT)
          
 
    def test_INR_breach_FD4(self):
        '''INR Simulated Smoke Test, breach detection at FD4
    
        This test steps through the INR process to the point of
        getting a result on screen.
    
        The Test requires an instrumented device and strip.
    
        The strip detect sample detect and fluid detect points are controlled
        via the Pi breakout, the Strip used has a scanned image of the strip
        for edge detect and a barcode for the read.
    
        The UI is driven via the console touch command.
    
        This test could be read as::
    
            Given the UUT is ready to measure INR
            When a sample is applied
            When the door is closed
            When the fluid detects are triggered
            When the fluid is cleared from contact FD4
            Then the instrument triggers an error and aborts the test
    
        .. note:: This test does not validate the actual result it merely
                  registers that a result was returned.
    
    
        '''
        self.logging.info(
            '*** Test Start: INR Simulated Smoke Test, breach detection at FD4')
    
        self.inr_setup_no_patient()
           
        cmd=self.strip.clear_fluid_position_2_channel_1()
    
        assert self.wait_for_serial_output(ERROR_BREACH, timeout=20, test_step=True,wrapped_command=cmd), \
        'Failed to generate breach error'
    
        self.clear_error_and_complete_to_end()
          
        assert self._verify_test_error_code(), 'The wrong error code was generated, expected: {}'.format(ERROR_FLUID_CHANNEL_FLUID_FRONT)
    
        self.logging.info(
            '*** Test Complete: INR Simulated Smoke Test, breach detection at FD4')
          
    def test_INR_breach_FD6(self):
        '''INR Simulated Smoke Test, breach detection FD6
    
        This test steps through the INR process to the point of
        getting a result on screen.
    
        The Test requires an instrumented device and strip.
    
        The strip detect sample detect and fluid detect points are controlled
        via the Pi breakout, the Strip used has a scanned image of the strip
        for edge detect and a barcode for the read.
    
        The UI is driven via the console touch command.
    
        This test could be read as::
    
            Given the UUT is ready to measure INR
            When a sample is applied
            When the door is closed
            When the fluid detects are triggered
            When fluid is set and detected at contact FD6
            Then a breach detection error is triggered
            And the test is aborted
    
        .. note:: This test does not validate the actual result it merely
                  registers that a result was returned.
    
    
        '''
        self.logging.info(
            '*** Test Start: INR Simulated Smoke Test, breach detection at FD6')
    
        self.inr_setup_no_patient()
    
        cmd=self.strip.fluid_position_3_channel_1()
            
        assert self.wait_for_serial_output(ERROR_BREACH, timeout=20, test_step=True,wrapped_command=cmd),\
        'Failed to generate breach error'
    
        self.clear_error_and_complete_to_end()
          
        assert self._verify_test_error_code(), 'The wrong error code was generated, expected: {} '.format (ERROR_FLUID_CHANNEL_FLUID_FRONT)
    
        self.logging.info(
            '*** Test Complete: INR Simulated Smoke Test, breach detection at FD6')
        
    def test_INR_no_breach_error_expected(self):
        '''INR Simulated Smoke Test, fluid cleared after end of breach monitoring

        This test steps through the INR process to the point of
        getting a result on screen.

        The Test requires an instrumented device and strip.

        The strip detect sample detect and fluid detect points are controlled
        via the Pi breakout, the Strip used has a scanned image of the strip
        for edge detect and a barcode for the read.

        The UI is driven via the console touch command.

        This test could be read as::

            Given the UUT is ready to measure INR
            When a sample is applied
            When the door is closed
            When the fluid detects are triggered
            When a suitable illumination profile is given
            When fluid contacts are broken at FD4 after a clotime is found
            Then an appropriate INR result is displayed
            And no breach error is detected

        .. note:: This test does not validate the actual result it merely
                  registers that a result was returned.


        '''

        self.logging.info(
            '*** Test Start: INR Simulated Smoke Test, no breach monitoring')

        self.inr_setup_no_patient()

        verdict = self.run_inr_sequence_with_ohct(
            DIGIPOT_VALUES, LOWER_INR_TIMES, WHOLE_BLOOD_FILTER, trigger_breach = True)

        self.complete_to_end()

        assert verdict, 'INR failed to generate result'

        self.logging.info(
            '*** Test Complete: INR Simulated Smoke Test, no breach monitoring')
