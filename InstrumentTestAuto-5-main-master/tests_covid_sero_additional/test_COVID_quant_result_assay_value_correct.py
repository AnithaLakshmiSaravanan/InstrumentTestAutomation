'''
Created on 7th Sept 2020

Test for COVID Serology assay - Using Capillary sample type.

This test verifies that in the case where no quantitative parameters results
thresholding with percentage blocks are used in addition to Quantitative Results
Parameters blocks, then there is a one-to-one relationship between assay index
number and result index number.
 
The lot cal file for this test was modified from the master Covid serology lot calibration file
to remove Qualitative Result Parameters - Thresholding with Percentage Check block for Result 
Index 2 and 3, and Qualitative Result Parameter block for Result Index 3 has a Quantitative Result Parameters
- Thresholding with Percentage Check block pointing to Assay 2 again.

S-RD-DOUT-00230 SARS-CoV-2 Antibody Assay Processing Requirements

@author: LM
'''

from __future__ import absolute_import
from framework.assay_general.TR_File import TestResultFile
from framework.assay_general.TR_List import TestResultList
from framework.immuno.base_test_covid_sero import BaseTestCovidSero
from framework.inr.inr_constants import TOLERANCE

COVID_NO_QUANT_THRESHOLDING_BLOCK_FILE1 = 'covid_binaries/covid_sero/Master_Covid_Sero_1000243_quant_no_thresholding_block.lct'


class TestCovidSeroQuantResultUpdated(BaseTestCovidSero):

    
    def get_optical_value_for_assay_2_and_3(self, optical_signal_list):
        ''' Extract the optical signal from patient test from channel 3
            which is the raw optical signal stored in Assay 2 and
            extract the optical signal from patient test from channel 2
            which is the raw optical signal stored in Assay 3
            :return: float corrected result - corrected optical signal from channel 2 and 3.
        '''

        self.logging.info(optical_signal_list)

        optical_signal_params_2 = optical_signal_list[2]
        corrected_result_2 = optical_signal_params_2["corrected_signal"]
        
        optical_signal_params_3 = optical_signal_list[1]
        corrected_result_3 = optical_signal_params_3["corrected_signal"]
        
        return corrected_result_2, corrected_result_3
    

    def get_quantitative_raw_result_from_TR(self):
        ''' Extract the raw quantitative result from result blocks 1 and 2 in test result file.
            This corresponds to qualitative result blocks 2 and 3 in the lot file.
        '''
        
        tr_list = TestResultList().get_list_of_results()
        tr_list.sort(reverse=True)
        test_result_set = tr_list[0]

        tr_file = TestResultFile(test_result_set)
        
        assay_name_2 = tr_file.result_x_assay_name(block_number = 1)
        assay_name_3 = tr_file.result_x_assay_name(block_number = 2)
        raw_result_2 = tr_file.result_x_raw_signal_value(block_number = 1)
        raw_result_3 = tr_file.result_x_raw_signal_value(block_number = 2)
        
        quantitative_assay_results = [assay_name_2, assay_name_3, float(raw_result_2), float(raw_result_3)]
        
        return quantitative_assay_results
        
        
    def verify_quantitative_result_block_maps_to_assay(self, quantitative_assay_results, optical_signal_assay_2, optical_signal_assay_3):
        '''Method to extract the raw optical signal from result blocks 2 and 3 
         and verify that the quantitative result block index 2 is using optical signal from
         assay 2 (kept in channel 3) and that the quantitative result block index 3 with
         quantitative thresholding block with percentage is also pointing to assay 2 and
         giving optical signal from assay 2 (kept in channel 3). It also verifies that the optical 
         signal from assay index 3 (kept in channel 2) is not used in result block index 3 does not 
         contain the optical signal from assay index 3 (channel 2)
         
         :return: boolean true - if same optical signal from channel 3 (assay 2) is kept
         in both result block 2 and 3 amd optical signal from channel 2 (assay index 3) 
         is not kept in result block index 3.
        '''
        same_assay_used = False
        
        assay_name_2 = quantitative_assay_results[0]
        assay_name_3 = quantitative_assay_results[1]
        raw_result_2 = round(quantitative_assay_results[2], 2)
        raw_result_3 = round(quantitative_assay_results[3], 2)
        
        optical_signal_assay_2 = round(optical_signal_assay_2, 2)
        optical_signal_assay_3 = round(optical_signal_assay_3, 2)
        
        self.logging.info('Assay name and raw result for result block 2: {} and {}'.format(assay_name_2, raw_result_2))
        self.logging.info('Assay name and raw result for result block 3: {} and {}'.format(assay_name_3, raw_result_3))
        self.logging.info('Optical signal stored in channel 3 for Assay 2: {}'.format(optical_signal_assay_2))
        self.logging.info('Optical signal stored in channel 2 for Assay 3: {}'.format(optical_signal_assay_3))
        
        assay_2_diff = abs(raw_result_2 - optical_signal_assay_2)
        assay_3_diff = abs(raw_result_3 - optical_signal_assay_2)
        assay_3_1to1 = abs(raw_result_3 - optical_signal_assay_3)
        
        if ((assay_name_2 != assay_name_3) and (assay_3_1to1 >= TOLERANCE) and (assay_2_diff <= TOLERANCE) and (assay_3_diff <= TOLERANCE)):
            same_assay_used = True
            
        return same_assay_used
            

    def test_Covid_Sero_no_quant_thresholding_block_with_percentage(self):
        '''COVID serology simulated system test.
   
        This test steps through the serology process to the point of
        getting a result on screen.
   
        The Test requires an instrumented device and strip.
   
        The strip detect sample detect and fluid detect points are controlled
        via the Pi breakout, the Strip used has a scanned image of the strip
        for edge detect and a barcode for the read.
   
        The UI is driven via the console touch command.
           
        Test outputs:
            - When a lot calibration file contains Quantitative Result Parameters block and no
            Quantitative Result Parameters - Thresholding with Percentage block then the Result 
            index indicated in Quantitative Result Parameters block should point to the corresponding
            Assay index but if a Quantitative Result Parameters - Thresholding with Percentage block
            is followed then the result index should point to the assay indicated in the thresholding block
            
            Here Quantitative Result Parameters block for Result Index 2 has no Thresholding with Percentage
            block and should therefore use corresponding Assay 2 and Quantitative Result parameters block for
            Result Index 3 has a Thresholding with Percentage block that indicates Assay 2 and should therefore
            use optical signal stored in Assay 2 instead of Assay 3.

        .. note:: This test does not validate the actual result it merely
                  registers that a result was returned.
   
   
        '''
        # Copy the appropriate Lot file from those available.
        assert self.overwrite_and_program_new_lot_file(
            lct_file_path= COVID_NO_QUANT_THRESHOLDING_BLOCK_FILE1), 'Error programming new tag.'
           
        self.logging.info(
            '*** Test Start: Covid serology system test - Verify test result blocks with no quantitative thresholding '
            'blocks.')
    
        self.covid_sero_setup_no_patient_details()

        verdict, optical_signal_list, _ = self.run_covid_sequence_and_get_optical_values()
            
        self.complete_to_end()

        assert verdict, 'COVID failed to generate result - Check if QOS is negative.'
        
        optical_signal_assay_2, optical_signal_assay_3 = self.get_optical_value_for_assay_2_and_3(optical_signal_list)
        
        quantitative_assay_results = self.get_quantitative_raw_result_from_TR()
        
        same_assay_used_in_result_blocks = self.verify_quantitative_result_block_maps_to_assay(
            quantitative_assay_results, optical_signal_assay_2, optical_signal_assay_3)
        
        assert same_assay_used_in_result_blocks, 'ERROR: Different assay result displayed in result blocks 2 and 3.'
   
        self.logging.info(
            '*** Test Complete: Covid serology system test - Verify test result blocks with no quantitative thresholding blocks.')

