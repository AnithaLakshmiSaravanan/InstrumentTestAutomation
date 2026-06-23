'''
Testing Chosen sample type matches
HCT measurements

Verifying INRP 114, INRP 016

Ref: S-RD-DOUT-00080

Created on 14 Feb 2019

@author: tp
'''

from __future__ import absolute_import
from framework.inr.base_test_inr import BaseTestInr
from framework.assay_general.TR_List import TestResultList
from framework.assay_general.TR_File import TestResultFile

from framework.inr.inr_constants import DIGIPOT_VALUES, LOWER_INR_TIMES
from framework.assay_general.constants import PLASMA_FILTER, WHOLE_BLOOD_FILTER, HCT_OUT_OF_RANGE_FILTER, PLASMA, FINGER_STICK_BLOOD, ERROR_CODE_INVALID_SAMPLE, NO_ERROR_CODE


class TestInrSampleAddedMatchesSelected(BaseTestInr):

    @classmethod
    def setup_class(cls):
        pass  # The normal setup procedure will be performed for every test
    
    @classmethod
    def teardown_class(cls):
        pass  # the normal teardown procedure will be performed for every test
        
        
    def setup(self):
        """ Set up before performing each INR test to reset system.
        
        """
        # Step 1.
        super(TestInrSampleAddedMatchesSelected, self).setup_class()
        super(TestInrSampleAddedMatchesSelected, self).setup()
        
        
    def teardown(self):
        """ Tear down after performing one INR test
        Give system time to cool down before starting again.
        
        """
        # Steps 141 - 142.
        super(TestInrSampleAddedMatchesSelected, self).teardown_class()
        
    
    def _verify_sample_type_and_error_code(self, error_code_expected, sample_type_expected):
        """ Print out the test result file and return sample type and error code
            :return: true if the sample type and error code match what was expected.
        """
        
        tr_list = TestResultList().get_list_of_results()
        tr_list.sort(reverse=True)
        test_result_set = tr_list[0]

        tr_file = TestResultFile(test_result_set)
        
        error_code = tr_file.tst_error_code
        sample_type = tr_file.sample_type

        return (error_code == int(error_code_expected) and sample_type == sample_type_expected)
    
    
    def test_INR_fingerstick_vs_fingerstick(self):
        '''INR Simulated Smoke Test, Fingerstick vs. Fingerstick

        This test steps through the INR process to the point of
        getting a result on screen.

        The Test requires an instrumented device and strip.

        The strip detect sample detect and fluid detect points are conterolled
        via the Pi breakout, the Strip used has a scanned image of the strip
        for edge detect and a barcode for the read.

        The UI is driven via the console touch command.

        This test tests the following scenarios:

            If Fingerstick is chosen and HCT% indicates blood - valid INR Result

        .. note:: This test does not validate the actual result it merely
                  registers that a result was returned.


        '''
        self.logging.info(
            '*** Test Start: Fingerstick chosen vs. Fingerstick measured')
        
        # Steps 50 - 59.
        self.inr_setup_no_patient()
        
        # Steps 60 - 62.
        verdict = self.run_inr_sequence_with_ohct(
            DIGIPOT_VALUES, LOWER_INR_TIMES, WHOLE_BLOOD_FILTER)
        
        assert verdict, 'INR failed to generate result'
        
        # Steps 63 - 68.
        self.complete_to_end()
        
        # Steps 69 - 71.
        assert self._verify_sample_type_and_error_code(NO_ERROR_CODE, FINGER_STICK_BLOOD),\
            'ERROR: Failed to verify Sample type and Error Code.'

        self.logging.info(
            '*** Test Complete: Fingerstick chosen vs. Fingerstick measured')


    def test_INR_fingerstick_vs_plasma(self):
        '''INR Simulated Smoke Test, Fingerstick vs. Plasma

        This test steps through the INR process to the point of
        getting a result on screen.

        The Test requires an instrumented device and strip.

        The strip detect sample detect and fluid detect points are controlled
        via the Pi breakout, the Strip used has a scanned image of the strip
        for edge detect and a barcode for the read.

        The UI is driven via the console touch command.

        This test tests the following scenarios:

            If Fingerstick is chosen and HCT% indicates plasma - Error

        .. note:: This test does not validate the actual result it merely
                  registers that a result was returned.


        '''
        self.logging.info(
            '*** Test Start: Fingerstick chosen vs. Plasma measured')
        
        # Steps 2 - 16.
        self.inr_setup_no_patient()
        
        # Steps 17 - 19.
        verdict = self.run_inr_sequence_with_ohct(
            DIGIPOT_VALUES, LOWER_INR_TIMES, PLASMA_FILTER)
        
        assert not verdict, 'INR generated a result'
        
        # Step 20.
        self.catch_and_clear_hematocrit_out_of_range_error()
        
        # Steps 21 - 24.
        self.complete_to_end()
        
        # Steps 25 - 27.
        assert self._verify_sample_type_and_error_code(ERROR_CODE_INVALID_SAMPLE, FINGER_STICK_BLOOD),\
            'ERROR: Failed to verify Sample type and Error Code.'

        self.logging.info(
            '*** Test Complete: Fingerstick chosen vs. Plasma measured')
        

    def test_INR_fingerstick_vs_out_of_range(self):
        '''INR Simulated Smoke Test, Fingerstick vs. Out of Range

        This test steps through the INR process to the point of
        getting a result on screen.

        The Test requires an instrumented device and strip.

        The strip detect sample detect and fluid detect points are controlled
        via the Pi breakout, the Strip used has a scanned image of the strip
        for edge detect and a barcode for the read.

        The UI is driven via the console touch command.

        This test tests the following scenarios:

            If Fingerstick is chosen and HCT% is out of range - Error

        .. note:: This test does not validate the actual result it merely
                  registers that a result was returned.


        '''
        self.logging.info(
            '*** Test Start: Fingerstick chosen vs. Out of Range')
        
        # Steps 29 - 38.
        self.inr_setup_no_patient()
        
        # Steps 39 - 41.
        verdict = self.run_inr_sequence_with_ohct(
            DIGIPOT_VALUES, LOWER_INR_TIMES, HCT_OUT_OF_RANGE_FILTER)
        
        assert not verdict, 'INR generated a result'
        
        # Steps 42.
        self.catch_and_clear_hematocrit_out_of_range_error()
        
        # Steps 43 - 46.
        self.complete_to_end()
        
        # Steps 47 - 49.
        assert self._verify_sample_type_and_error_code(ERROR_CODE_INVALID_SAMPLE, FINGER_STICK_BLOOD),\
            'ERROR: Failed to verify Sample type and Error Code.'

        self.logging.info(
            '*** Test Complete: Fingerstick chosen vs. Out of Range')
        
        
    def test_INR_plasma_vs_plasma(self):
        '''INR Simulated Smoke Test, Plasma vs. Plasma

        This test steps through the INR process to the point of
        getting a result on screen.

        The Test requires an instrumented device and strip.

        The strip detect sample detect and fluid detect points are controlled
        via the Pi breakout, the Strip used has a scanned image of the strip
        for edge detect and a barcode for the read.

        The UI is driven via the console touch command.

        This test tests the following scenarios:

            If Plasma is chosen and HCT% indicates plasma - valid INR Result

        .. note:: This test does not validate the actual result it merely
                  registers that a result was returned.


        '''
        self.logging.info(
            '*** Test Start: Plasma chosen vs. Plasma measured')
        
        # Steps 119 - 128.
        self.inr_setup_no_patient_plasma()
        
        # Steps 129 - 131.
        verdict = self.run_inr_sequence_with_ohct(
            DIGIPOT_VALUES, LOWER_INR_TIMES, PLASMA_FILTER)
        
        assert verdict, 'INR failed to generate a result'
        
        # Steps 133 - 137.
        self.complete_to_end()
        
        # Steps 138 - 140.
        assert self._verify_sample_type_and_error_code(NO_ERROR_CODE, PLASMA),\
            'ERROR: Failed to verify Sample type and Error Code.'

        self.logging.info(
            '*** Test Complete: Plasma chosen vs. Plasma measured')
        
        
    def test_INR_plasma_vs_fingerstick(self):
        '''INR Simulated Smoke Test, Plasma vs. Fingerstick

        This test steps through the INR process to the point of
        getting a result on screen.

        The Test requires an instrumented device and strip.

        The strip detect sample detect and fluid detect points are controlled
        via the Pi breakout, the Strip used has a scanned image of the strip
        for edge detect and a barcode for the read.

        The UI is driven via the console touch command.

        This test tests the following scenarios:

            If plasma is chosen and HCT% indicates blood - Error

        .. note:: This test does not validate the actual result it merely
                  registers that a result was returned.


        '''
        self.logging.info(
            '*** Test Start: Plasma chosen vs. Fingerstick measured')
        
        # Steps 73 - 82.
        self.inr_setup_no_patient_plasma()
        
        # Steps 83 - 85.
        verdict = self.run_inr_sequence_with_ohct(
            DIGIPOT_VALUES, LOWER_INR_TIMES, WHOLE_BLOOD_FILTER)
        
        assert not verdict, 'INR generated a result'
        
        # Step 86.
        self.catch_and_clear_hematocrit_out_of_range_error()
        
        # Steps 87 - 91.
        self.complete_to_end()
        
        # Steps 92 - 94.
        assert self._verify_sample_type_and_error_code(ERROR_CODE_INVALID_SAMPLE, PLASMA),\
            'ERROR: Failed to verify Sample type and Error Code.'

        self.logging.info(
            '*** Test Complete: Plasma chosen vs. Fingerstick measured')
        
        
    def test_INR_plasma_vs_out_of_range(self):
        '''INR Simulated Smoke Test, Plasma vs. Out of Range

        This test steps through the INR process to the point of
        getting a result on screen.

        The Test requires an instrumented device and strip.

        The strip detect sample detect and fluid detect points are controlled
        via the Pi breakout, the Strip used has a scanned image of the strip
        for edge detect and a barcode for the read.

        The UI is driven via the console touch command.

        This test tests the following scenarios:

            If plasma is chosen and HCT% is out of range - Error

        .. note:: This test does not validate the actual result it merely
                  registers that a result was returned.


        '''
        self.logging.info(
            '*** Test Start: Plasma chosen vs. Out of Range measured')
        
        # Steps 96 - 105.
        self.inr_setup_no_patient_plasma()
        
        # Steps 106 - 108.
        verdict = self.run_inr_sequence_with_ohct(
            DIGIPOT_VALUES, LOWER_INR_TIMES, HCT_OUT_OF_RANGE_FILTER)
        
        assert not verdict, 'INR generated a result'
        
        # Step 109.
        self.catch_and_clear_hematocrit_out_of_range_error()
        
        # Steps 110 - 114.
        self.complete_to_end()
        
        # Steps 115 - 117.
        assert self._verify_sample_type_and_error_code(ERROR_CODE_INVALID_SAMPLE, PLASMA),\
            'ERROR: Failed to verify Sample type and Error Code.'

        self.logging.info(
            '*** Test Complete: Plasma chosen vs. Out of Range measured')
