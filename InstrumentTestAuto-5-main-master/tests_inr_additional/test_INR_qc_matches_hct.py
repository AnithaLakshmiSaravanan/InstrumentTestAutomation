'''
Created on 20th of May 2019

Test to verify INRP 015 and 115 - 
INRP 015: For user selected QC tests the instrument shall automatically set the sample type to Quality Control Solution

INRP 115: The instrument shall check the calibrated Haematocrit result is within the limits specified
in the Lot Calibration File for the appropriate sample type (Control solution for QC test, blood for patient test)

Note: Plasma must be between 0% and the Plasma Haematocrit Limit (5%) specified in the Lot Calibration File.

Blood samples must be between the Minimum HCT for Blood (25%) and the Maximum HCT for Blood (55%)

Ref: S-RD-DOUT-00080

Note: QC Levels are:
Very Low - 1
Low - 2
Medium - 3
High - 4
Very High -5

Once QC Level has been selected a corresponding 16 digit numerical value has to be entered in the format:
<100> <7-digit lot number> <00> <3-digit test type> <1 digit QC level>.

Where test type number is 002.

@author: TP

'''

from __future__ import absolute_import
from framework.assay_general.TR_File import TestResultFile
from framework.assay_general.TR_List import TestResultList
from framework.inr.base_test_inr import BaseTestInr
from framework.page_objects.quality_control import qc_level_2

from framework.inr.inr_constants import DIGIPOT_VALUES, LOWER_INR_TIMES
from framework.assay_general.constants import PLASMA_FILTER, LIQUID_CONTROL, WHOLE_BLOOD_FILTER, ERROR_CODE_INVALID_SAMPLE

# <100> <7-digit lot number> <00> <3-digit test type> <1 digit QC level>.
QC_LOW_LOT_NUMBER = "2220122333912399"


class TestInrQC(BaseTestInr):

    
    @staticmethod
    def _parse_test_result_file():
        """ Printing out the latest test result file and returning testErrorCode and sample
            
            :return: testErrorCode and sampleType
        """

        tr_list = TestResultList().get_list_of_results()
        tr_list.sort(reverse=True)
        test_result_set = tr_list[0]

        tr_file = TestResultFile(test_result_set)
        
        test_error_code = tr_file.tst_error_code
        
        sample_type = tr_file.sample_type

        return test_error_code, sample_type


    def test_INR_QC(self):
        '''INR Simulated System Test, QC sample vs HCT measured.
        
        This test steps through the INR process after choosing
        Quality Control from the home screen.

        The Test requires an instrumented device and strip.

        The strip detect sample detect and fluid detect points are controlled
        via the Pi breakout, the Strip used has a scanned image of the strip
        for edge detect and a barcode for the read.

        The UI is driven via the console touch command.

        This test could be read as::

            Given the UUT is ready to measure INR
            Given that Quality Control is chosen
            When a sample is applied
            When the door is closed 
            Then the instrument performs QC test.

        .. note:: This test does not validate the actual result it merely
                  registers that a result was returned.
        '''

        self.logging.info(
            '*** Test Start: Verifying QC sample selected vs. HCT measured.')
        
        # Logging in and selecting QC test - Low Level
        self.qc_setup(qc_level=qc_level_2, lot_number=QC_LOW_LOT_NUMBER)
        
        # Running INR test with no filter HCT ~ 0% = QC Control Solution
        verdict = self.run_inr_sequence_with_ohct(
            DIGIPOT_VALUES, LOWER_INR_TIMES, PLASMA_FILTER)
        
        # INR Result Generated
        assert verdict, 'INR failed to generate a result'
        
        self.complete_to_end()
        
        test_error_code, sample_type = self._parse_test_result_file()
        
        # Verifying that a test result file was created
        assert test_error_code == 0, 'ERROR: TestErrorCode found in Test Result File.'
        
        # Verifying that the sample type is automatically set to LIQUID_CONTROL
        assert sample_type == LIQUID_CONTROL, 'ERROR: Sample type not automatically set to QC Solution.'
        
        # Selecting QC test - Low Level from Home Screen
        # Lot file found in file system as it was not deleted
        self.qc_setup(
            log_in=False,
            scan_lot_file=False,
            qc_level=qc_level_2,
            lot_number=QC_LOW_LOT_NUMBER)

        # Running INR test with WHOLE BLOOD filter HCT ~ 32%
        verdict = self.run_inr_sequence_with_ohct(
            DIGIPOT_VALUES, LOWER_INR_TIMES, WHOLE_BLOOD_FILTER)
        
        # INR Result not generated as sample is measured out of range
        assert not verdict, 'INR generated a result'
        
        # Clear HCT out of range Error and complete to end.
        self.catch_and_clear_hematocrit_out_of_range_error()
        
        self.complete_to_end()
        
        # Verifying that Invalid Sample Error Code is in the test result file.
        test_error_code, sample_type = self._parse_test_result_file()
        
        # Verifying that a test result file was created and contains testErrorCode = 2105
        assert test_error_code == int(ERROR_CODE_INVALID_SAMPLE), 'ERROR: TestErrorCode not found in Test Result File.'
        
        # Verifying that the sample type is automatically set to LIQUID_CONTROL
        assert sample_type == LIQUID_CONTROL, 'ERROR: Sample type not automatically set to QC Solution.'

        self.logging.info(
            '*** Test Complete: Verifying QC sample selected vs. HCT measured.')
