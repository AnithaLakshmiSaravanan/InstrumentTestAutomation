
'''
Created on 6th July 2020

This test verifies INRP 011:

The Instrument shall identify the Test Strip as an INR test
when the Lot Calibration File for the lot number indicates
that the Test Type is an INR test.

@author: TP

'''

from __future__ import absolute_import
from framework.assay_general.constants import LOT_FILE, WHOLE_BLOOD_FILTER
from framework.assay_general.Lot_File import LotFileFromDevice
from framework.inr.base_test_inr import BaseTestInr
from framework.inr.inr_constants import (INR_HEADER_FILE, DIGIPOT_VALUES, LOWER_INR_TIMES,
                                         INR_TST_TYPE_NAME, INR_TST_TYPE_NUMBER)
from framework.immuno.immuno_constants import DDIMER_TST_TYPE_NAME, DDIMER_TST_TYPE_NUMBER


TEST_TYPE_3_LOG_STR = "LOG: platform 'V5E2', can support LCF v0.13 data running a 3 test type"
NO_SCRIPT_IN_LOT_ERROR = "ERROR: No script for Lot file"

INR_WITH_DDIMER_TEST_TYPE_NUMBER = "inr_binaries/assay_processing_lcfs/Master_INR_1000243_with_DDimer_test_type_nr.lct"


class TestInrDDimerTestType(BaseTestInr):

    @classmethod
    def setup_class(cls):
        pass  # The normal setup procedure will be performed for every test
    
    @classmethod
    def teardown_class(cls):
        pass  # the normal teardown procedure will be performed for every test
    
    
    def setup(self):
        """ Setup lot files on instrument.
        We use the same script file in each case. Need to paused between sending each file to ensure the operation is
        complete.
        """
        super(TestInrDDimerTestType, self).setup_class()
        super(TestInrDDimerTestType, self).setup()
            

    def teardown(self):
        """ Delete lot files from instrument.
        """
        super(TestInrDDimerTestType, self).teardown_class()
        
        
    def inr_setup_no_patient_catch_tst_type_log(self,
                                                log_in=True,
                                                home_screen=True,
                                                scan_lot_file=True,
                                                patient_id=None,
                                                first_name=None,
                                                last_name=None,
                                                use_plasma=False):
        
        # Log in
        if log_in:
            self.do_login_user()

        # Select test
        if home_screen:
            self._select_patient_test_from_home_screen()

        # Add No patient details
        self._add_patient_details(patient_id, first_name, last_name)

        self._open_door_and_insert_strip(scan_lot_file=scan_lot_file)
        
        test_type_3_found = self.wait_for_serial_output(TEST_TYPE_3_LOG_STR,
                                                  timeout=10,
                                                  test_step=True)
        
        self._turn_on_led_for_edge_detect()

        # select sample type
        self._select_test_sample_type(use_plasma)
        
        return test_type_3_found
    
        
    def verify_tst_name_and_nr_from_lot_file(self, exp_tst_type_nr, exp_tst_type_name):
        """Open lot file and extract the test type and number.
        """
        
        lf = LotFileFromDevice()
        lf.read_lot_file(wrapped_command="file lfopen {}".format(LOT_FILE))
        
        actual_tst_type_nr = lf.tst_type_number
        actual_tst_type_name = lf.tst_type_name
        
        self.logging.info('Expected test type name and number: {} {}'.format(exp_tst_type_name, exp_tst_type_nr))
        self.logging.info('Actual Lot File test type name and number: {} {}'.format(actual_tst_type_name, actual_tst_type_nr))
        
        return (actual_tst_type_nr == exp_tst_type_nr and actual_tst_type_name == exp_tst_type_name)
        

    def test_INR_with_DDIMER_as_test_type(self):
        '''INR Simulated Smoke Test, Low INR Range

        This test steps through the INR process to the point of
        trying to run D-dimer script within an INR lot file.
        The instrument should throw an error and abort the test.

        The Test requires an instrumented device and strip.

        The strip detect sample detect and fluid detect points are controlled
        via the Pi breakout, the Strip used has a scanned image of the strip
        for edge detect and a barcode for the read.

        The UI is driven via the console touch command.

        This test could be read as::

            Given the UUT is ready to measure INR
            When a test strip is inserted and
            user is prompted to install a lot file
            the instrument should recognise that
            Test Type Number (D-dimer) does not match
            Test Strip Name of INR.

        .. note:: This test does not validate the actual result it merely
                  registers that a result was returned.


        '''
        
        # Copy the appropriate Lot file from those available.
        assert self.overwrite_and_program_new_lot_file(lct_file_path= INR_WITH_DDIMER_TEST_TYPE_NUMBER),\
        'Error programming new tag.'
        self.power_on_uut()
        
        self.logging.info(
            '*** Test Start: INR Simulated Smoke Test - Verifying test strip is correctly identified as D-Dimer.')

        test_type_3_found = self.inr_setup_no_patient_catch_tst_type_log()
        
        assert test_type_3_found, 'ERROR: Instrument running test type 3 log not found.'

        catch_error = self.wait_for_serial_output(NO_SCRIPT_IN_LOT_ERROR,
                                                  timeout=15,
                                                  test_step=False)
        
        assert catch_error, 'ERROR: Error message not found.'

        self.clear_error_and_complete_to_end(wait_for_test_screen=False, finish_from_test_result=False, open_the_door=False)
        
        assert self.verify_tst_name_and_nr_from_lot_file(DDIMER_TST_TYPE_NUMBER, DDIMER_TST_TYPE_NAME),\
        'ERROR: Wrong test type number or name in Lot File.'
        
        self.logging.info(
            '*** Test Complete: INR Simulated Smoke Test - Verifying test strip is correctly identified as D-Dimer.')


    def test_INR_with_INR_as_test_type(self):
        '''INR Simulated Smoke Test, Low INR Range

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
            Then an appropriate INR result is displayed

        .. note:: This test does not validate the actual result it merely
                  registers that a result was returned.


        '''
        
        self.logging.info(
            '*** Test Start: INR Simulated Smoke Test - Verifying test strip is correctly identified as INR.')

        self.inr_setup_no_patient()

        verdict = self.run_inr_sequence_with_ohct(
            DIGIPOT_VALUES, LOWER_INR_TIMES, WHOLE_BLOOD_FILTER)

        self.complete_to_end()

        assert verdict, 'INR failed to generate result'
        
        assert self.verify_tst_name_and_nr_from_lot_file(INR_TST_TYPE_NUMBER, INR_TST_TYPE_NAME),\
        'ERROR: Wrong test type number or name in Lot File.'
        
        self.logging.info(
            '*** Test Complete: INR Simulated Smoke Test - Verifying test strip is correctly identified as INR.')
