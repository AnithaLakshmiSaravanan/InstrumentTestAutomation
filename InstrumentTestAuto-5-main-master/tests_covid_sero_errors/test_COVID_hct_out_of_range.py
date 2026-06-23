'''
Adapted from test_DDIMER_hct_out_of_range.py on the 28th April 2020

This test verifies that the instrument displays an error
and aborts the test when the calibrated HCT measured does not 
match the sample selected by the user.

This test verifies requirements V5P2-SSYSREQ-17887 and V5P2-SSYSREQ-17888

Ref: S-RD-DOUT-00230 SARS-CoV-2 Ab Assay Proc Spec

@author: LM
'''

from __future__ import absolute_import
from framework.assay_general.constants import (WHOLE_BLOOD_FILTER, PLASMA_FILTER, FINGER_STICK_BLOOD,
                                               VENOUS_BLOOD, PLASMA, ERROR_CODE_INVALID_SAMPLE, LIQUID_CONTROL,
                                               SERUM)
from framework.immuno.base_test_covid_sero import BaseTestCovidSero


class TestCovidHctOutOfRange(BaseTestCovidSero):

    @classmethod
    def setup_class(cls):
        pass # Performed as part of "test setup"

    @classmethod
    def teardown_class(cls, format_sd=True):
        pass # Performed as part of "test teardown"

    def setup(self):
        '''Always run at the start of each test'''
        super(TestCovidHctOutOfRange, self).setup_class()
        super(TestCovidHctOutOfRange, self).setup()

    def teardown(self):
        '''Always run at the end of each test'''
        super(TestCovidHctOutOfRange, self).teardown_class(format_sd=False)

 
    def test_Covid_Sero_out_of_range_capillary(self):
        '''Covid Serology simulated system test. 
        This test verifies that the software correctly checks that the calibrated measured HCT
        matches the sample chosen by the user.
  
        This test verifies that the software correctly checks that the calibrated measured HCT
        matches the sample chosen by the user, here capillary blood.
          
        The test requires an instrumented device and strip.
  
        The strip detect sample detect and fluid detect points are controlled
        via the Pi breakout, the Strip used has a scanned image of the strip
        for edge detect and a barcode for the read.
  
        The UI is driven via the console touch command.
  
        If the calibrated HCT measured does not match the sample selected by the user then the 
        instrument should abort the test and display an error.
  
  
        '''
          
        self.logging.info(
            '*** Test Start: Covid serology simulated system test - HCT out of range - Capillary.')
  
        self.covid_sero_setup_no_patient_details(sample='Capillary', ohct_filter=PLASMA_FILTER)
          
        verdict = self.run_covid_sequence()
          
        self.catch_and_clear_hematocrit_out_of_range_error()
          
        self.complete_to_end()

        assert not verdict, 'ERROR: Invalid sample error not found'
          
        assert self._verify_sample_type_and_error_code(ERROR_CODE_INVALID_SAMPLE, FINGER_STICK_BLOOD),\
            'ERROR: Failed to verify Sample type and Error Code.'
          
        self.logging.info('*** Test Complete: Covid serology simulated system test - HCT out of range - Capillary.')
          
          
    def test_Covid_Sero_out_of_range_venous(self):
        '''Covid Serology simulated system test. 
        This test verifies that the software correctly checks that the calibrated measured HCT
        matches the sample chosen by the user.
  
          
        This test verifies that the software correctly checks that the calibrated measured HCT
        matches the sample chosen by the user, here Venous blood.
  
          
        The test requires an instrumented device and strip.
  
        The strip detect sample detect and fluid detect points are controlled
        via the Pi breakout, the Strip used has a scanned image of the strip
        for edge detect and a barcode for the read.
  
        The UI is driven via the console touch command.
  
        If the calibrated HCT measured does not match the sample selected by the user then the 
        instrument should abort the test and display an error.
  
        '''
          
        self.logging.info(
            '*** Test Start: Covid serology simulated system test - HCT out of range - Venous.')
  
        self.covid_sero_setup_no_patient_details(sample='Venous', ohct_filter=PLASMA_FILTER)
          
        verdict = self.run_covid_sequence()
          
        self.catch_and_clear_hematocrit_out_of_range_error()
          
        self.complete_to_end()

        assert not verdict, 'ERROR: Invalid sample error not found'
          
        assert self._verify_sample_type_and_error_code(ERROR_CODE_INVALID_SAMPLE, VENOUS_BLOOD),\
            'ERROR: Failed to verify Sample type and Error Code.'
          
        self.logging.info('*** Test Complete: Covid serology simulated system test - HCT out of range - Venous.')
         
 
    def test_Covid_Sero_out_of_range_plasma(self):
        '''Covid Serology simulated system test. 
        This test verifies that the software correctly checks that the calibrated measured HCT
        matches the sample chosen by the user.
  
        This test verifies that the software correctly checks that the calibrated measured HCT
        matches the sample chosen by the user, here plasma.
          
        The test requires an instrumented device and strip.
  
        The strip detect sample detect and fluid detect points are controlled
        via the Pi breakout, the Strip used has a scanned image of the strip
        for edge detect and a barcode for the read.
  
        The UI is driven via the console touch command.
  
        If the calibrated HCT measured does not match the sample selected by the user then the 
        instrument should abort the test and display an error.
   
        '''
           
        self.logging.info(
            '*** Test Start: Covid serology simulated system test - HCT out of range - Plasma.')
   
        self.covid_sero_setup_no_patient_details(sample='Plasma', ohct_filter=WHOLE_BLOOD_FILTER)
           
        verdict = self.run_covid_sequence()
          
        assert not verdict, 'ERROR: Invalid sample error not found'
          
        self.catch_and_clear_hematocrit_out_of_range_error()
          
        self.complete_to_end()
          
        assert self._verify_sample_type_and_error_code(ERROR_CODE_INVALID_SAMPLE, PLASMA),\
            'ERROR: Failed to verify Sample type and Error Code.'
           
        self.logging.info(
            '*** Test Complete: Covid serology simulated system test - HCT out of range - Plasma.')
        
  
    def test_Covid_Sero_out_of_range_serum(self):
        '''Covid Serology simulated system test. 
        This test verifies that the software correctly checks that the calibrated measured HCT
        matches the sample chosen by the user.
   
        This test verifies that the software correctly checks that the calibrated measured HCT
        matches the sample chosen by the user, here plasma.
           
        The test requires an instrumented device and strip.
   
        The strip detect sample detect and fluid detect points are controlled
        via the Pi breakout, the Strip used has a scanned image of the strip
        for edge detect and a barcode for the read.
   
        The UI is driven via the console touch command.
   
        If the calibrated HCT measured does not match the sample selected by the user then the 
        instrument should abort the test and display an error.
    
        '''

           
        self.logging.info(
            '*** Test Start: Covid serology simulated system test - HCT out of range - Serum.')
   
        self.covid_sero_setup_no_patient_details(sample='Serum', ohct_filter=WHOLE_BLOOD_FILTER)
           
        verdict = self.run_covid_sequence()
          
        assert not verdict, 'ERROR: Invalid sample error not found'
          
        self.catch_and_clear_hematocrit_out_of_range_error()
          
        self.complete_to_end()
          
        assert self._verify_sample_type_and_error_code(ERROR_CODE_INVALID_SAMPLE, SERUM),\
            'ERROR: Failed to verify Sample type and Error Code.'
           
        self.logging.info(
            '*** Test Complete: Covid serology simulated system test - HCT out of range - Serum.')
         
 
    def test_Covid_Sero_out_of_range_qc(self):
        '''Covid Serology simulated system test. 
        This test verifies that the software correctly checks that the calibrated measured HCT
        matches the sample chosen by the user.
 
        This test verifies that the software correctly checks that the calibrated measured HCT
        matches the sample chosen by the user, here quality control solution.
         
        The test requires an instrumented device and strip.
 
        The strip detect sample detect and fluid detect points are controlled
        via the Pi breakout, the Strip used has a scanned image of the strip
        for edge detect and a barcode for the read.
 
        The UI is driven via the console touch command.
 
        If the calibrated HCT measured does not match the sample selected by the user then the 
        instrument should abort the test and display an error.
  
        '''
          
        self.logging.info(
            '*** Test Start: Covid serology simulated system test - HCT out of range - QC.')
  
        self.qc_setup_covid_ab(ohct_filter=WHOLE_BLOOD_FILTER)
          
        verdict = self.run_covid_sequence()
         
        assert not verdict, 'ERROR: Invalid sample error not found'
         
        self.catch_and_clear_hematocrit_out_of_range_error()
         
        self.complete_to_end()
         
        assert self._verify_sample_type_and_error_code(ERROR_CODE_INVALID_SAMPLE, LIQUID_CONTROL),\
            'ERROR: Failed to verify Sample type and Error Code.'
          
        self.logging.info(
            '*** Test Complete: Covid serology simulated system test - HCT out of range - QC.')

