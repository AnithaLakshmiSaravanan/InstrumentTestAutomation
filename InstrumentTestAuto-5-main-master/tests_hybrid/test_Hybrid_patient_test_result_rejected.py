'''
Created on 23rd April 2020

@author: ndh
'''

from __future__ import absolute_import
from framework.inr.base_test_inr_with_persistent_data import BaseTestInr_with_persistent_data
from framework.inr.inr_constants import (DIGIPOT_VALUES, LOWER_INR_TIMES)
from framework.assay_general.constants import ANIM_MED_WAIT, ANIM_MIN_WAIT, WHOLE_BLOOD_FILTER
from framework.GPIO.servo_driver import set_OHCT_position
from framework.comms.threaded_serial_comms import _get_comms_thread

class TestHybrid_patient_test_result_rejected(BaseTestInr_with_persistent_data):
    ''' This is the container class for the tests which test requirements
        SRS-3050 through to SRS-3082, which relate to the test result
        file parameters.

        Nosetests run the tests in alphabetical order, so the tests are named to
        do the following:

        - Initialise the Device under test into a known base state
        - Initialise the Nosetest environment
        - Perform 2 PT/INR tests, using the instrumented strip
          The 1st will be an error run (not using a filter strip to simulate sample applied)
          The 2nd will be a successful run, including Patient ID and Name
        - Save the results for each test run in persisent shared memory for the following SRS Tests
        - Perform tests covering the SRS requirements which check the data from the above INR tests
    '''
    test_result_sets = []
    
    @classmethod
    def teardown_class(cls):
        '''Default teardown for this test class.

        DON'T Power down the UUT but clear the GPIOs and other cleanup

        '''

        _thread=_get_comms_thread()

        if _thread:
            cls.logging.info("{} : teardown_class() ------------------------".format(__name__))

            cls.strip.cleanup()
            set_OHCT_position(1)
            cls.cleanup_serial()
            cls.logging.info( "teardown_class completed" )
        else:
            cls.logging.info( "teardown_class no Thread" )
    
    
    def setup(self):
        super(TestHybrid_patient_test_result_rejected, self).setup()
        self._define_tst_constants()


    def _define_tst_constants(self):
        self.test_constants = {"patientDetails":[{"ID":"0", "FIRST_NAME":"UNKNOWN", "LAST_NAME":"UNKNOWN"},
                                                 {"ID":"123456789", "FIRST_NAME":"Joe", "LAST_NAME":"Bloggs"}],
                               "validTestPurpose":("TEST_PURPOSE_PATIENT_TEST", "TEST_PURPOSE_QC", "TEST_PURPOSE_UNKNOWN"),
                               "validSampleTypes":("FINGERSTICK_BLOOD", "VENOUS_BLOOD"),
                               "test_1_comment":"Abcde-123!"}


    def _clear_modal_error_002(self):
        self.sleep(ANIM_MIN_WAIT)
        self.touch_ui_object(self.po.errors.ok_button_error002)
        self.sleep(ANIM_MIN_WAIT)

    '''
    .. note:: methods with "test" in the name are entry points for nosetests.
              They are executed in alphabetical order.
              While the test order is defined, they are all
              initiated simultaneously before any tests are run
    '''

    def test_inr_fingerstick_reject_with_comment(self):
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
        self.log_start('test_inr_fingerstick_reject_with_comment')
        self.logging.info("Test Start: test_inr_fingerstick_reject_with_comment")

        '''
        ++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++
        '''
        # Pass 1 with No Patient Details and Reject with a comment
        self.inr_setup_no_patient()

        # Read the Lot_File Data
        self.read_the_lot_file()

        # Get the Optical Cal Values from the EEPROM
        self.read_the_optical_calibration_data()

        verdict = self.run_inr_sequence_with_ohct(DIGIPOT_VALUES,
                                                  LOWER_INR_TIMES,
                                                  WHOLE_BLOOD_FILTER)
        
        self.complete_to_end(
            postprocess_results=True, comment=self.test_constants["test_1_comment"], accept=False)
        
        assert verdict, 'INR failed to generate result'
        self.sleep(ANIM_MED_WAIT)

        self.logging.info("Test Complete: test_inr_fingerstick_reject_with_comment")

