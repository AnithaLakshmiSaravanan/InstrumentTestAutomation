'''
Created on June 2023

@author: DKN

This test file checks that parsing failures due to invalid UOM infomation occur
when the user attempts to load an LCT during the patient test workflow.
This test is represented by V5P2-SSYSVRF-16002 

The LCT files used to create the .bin files for this test can be found
attached to Jira ticket POC-17764
https://jira-quantum.lumiradx.com/browse/POC-17764
'''

from __future__ import absolute_import

from framework.assay_general.constants import MINIMAL_PAUSE
from framework.config.ui_strings import UI_STRINGS
from framework.immuno.base_test_immuno import BaseTestImmuno

MAX_SELECT_UNITS = 'uom_error_case_binaries/Case1.bin'
MIN_SELECT_UNITS = 'uom_error_case_binaries/Case2.bin'
MAX_SPECIFIED_UNITS = 'uom_error_case_binaries/Case3.bin'
NUMBER_UNIT_MISMATCH_1 = 'uom_error_case_binaries/Case4.bin'
NUMBER_UNIT_MISMATCH_2 = 'uom_error_case_binaries/Case5.bin'
NO_DISPLAYABLE_UNITS = 'uom_error_case_binaries/Case7.bin'
MAX_DISPLAYABLE_UNITS = 'uom_error_case_binaries/Case9.bin'
HEADER_BASE_CHECK = 'uom_error_case_binaries/Case8.bin'
HEADER_VERION_0_CHECK = 'uom_error_case_binaries/Case6.bin'
LOT_HEADER_FILE = 'uom_error_case_binaries/file0.bin'


class TestErrorCases(BaseTestImmuno):

    def setup(self):
        '''Always run at the start of each test'''
        self.setup_class()
        super(TestErrorCases, self).setup()
    
    @classmethod
    def teardown_class(cls):
        pass  # the normal teardown procedure will be performed for every test

    def teardown(self):
        """ Delete lot files from instrument.
        """
        super(TestErrorCases, self).teardown_class()

    def uom_setup_with_patient_user_setup(self,
                                          log_in=True,
                                          home_screen=True,
                                          patient_id=None,
                                          first_name=None,
                                          last_name=None):

        if log_in:
            self.do_login_user()

        if home_screen:
            self._select_patient_test_from_home_screen()

        self._add_patient_details(patient_id, first_name, last_name)

        self._wait_for_insert_strip_screen()

        self._open_the_door()

        self._insert_a_strip(UI_STRINGS.ADD_LOT_MODAL)


    def uom_read_calibration_lot_file_with_error(self, expected_error="not saved"):
        self.sleep(MINIMAL_PAUSE)
        
        self.touch_ui_object(self.po.popups.manual_install_button)

        return self.wait_for_serial_output(wait_for_value=expected_error, test_step=True)


    def test_maximum_selectable_units(self):
        '''
        V5P2-SSYSREQ-22303

        Given a LCT with max selectable units > 6
        When the user attempts to load the LCT
        Then the instrument reports an error
        '''
        self.logging.info('*** Test Start: UOM maximum selectable units > 6.')

        #load invalid lcf to nfc tag
        assert self.overwrite_and_program_new_lot_file(LOT_HEADER_FILE,
                                                       MAX_SELECT_UNITS), 'Error programming new tag.'
        
        self.sleep(MINIMAL_PAUSE)

        #Start a patient test without details and insert a strip
        self.uom_setup_with_patient_user_setup()

        #Attempt to load the invalid LCT
        error_rsp_raw = self.uom_read_calibration_lot_file_with_error(expected_error="2217")

        error_rsp_string = error_rsp_raw.replace('\r', '').replace('\n', '')

        assert 'parsing failure' in error_rsp_string, 'FAIL: Lot parsing failure string not found'
        assert 'too many selectable units' in error_rsp_string, 'FAIL: Too many selectable units string not found'

        self.logging.info('*** Test Complete: UOM maximum selectable units > 6.')

    
    def test_minimum_selectable_units(self):
        '''
        V5P2-SSYSREQ-22316


        Given a LCT with min selectable units > max selectable units
        When the user attempts to load the LCT
        Then the instrument reports an error
        '''
        self.logging.info('*** Test Start:  UOM minimum selectable units > maximum selectable units')


        #load invalid lcf to nfc tag
        assert self.overwrite_and_program_new_lot_file(LOT_HEADER_FILE,
                                                       MIN_SELECT_UNITS), 'Error programming new tag.'
        
        self.sleep(MINIMAL_PAUSE)
        
        #Start a patient test without details and insert a strip
        self.uom_setup_with_patient_user_setup()

        #Attempt to load the invalid LCT
        error_rsp_raw = self.uom_read_calibration_lot_file_with_error(expected_error="2217")

        error_rsp_string = error_rsp_raw.replace('\r', '').replace('\n', '')

        assert 'parsing failure' in error_rsp_string, 'FAIL: Lot parsing failure string not found'
        assert 'min selectable units (5) exceeds max (4)' in error_rsp_string, 'FAIL: string not found'

        self.logging.info('*** Test Complete:  UOM minimum selectable units > maximum selectable units')

    
    def test_max_specified_units(self):
        '''
        V5P2-SSYSREQ-22284

        Given a LCT with more than 10 result units in uomblock
        When the user attempts to load the LCT
        Then the instrument reports an error
        '''

        self.logging.info('*** Test Start: UOM maximum specified units > 10')

        #load invalid lcf to nfc tag
        assert self.overwrite_and_program_new_lot_file(LOT_HEADER_FILE,
                                                       MAX_SPECIFIED_UNITS), 'Error programming new tag.'
        
        self.sleep(MINIMAL_PAUSE)
        
        #Start a patient test without details and insert a strip
        self.uom_setup_with_patient_user_setup()

        #Attempt to load the invalid LCT
        error_rsp_raw = self.uom_read_calibration_lot_file_with_error(expected_error="2217")

        error_rsp_string = error_rsp_raw.replace('\r', '').replace('\n', '')

        assert 'parsing failure' in error_rsp_string, 'FAIL: Lot parsing failure string not found'
        assert 'error: ERROR_LOTFILE_INVALID' in error_rsp_string, 'FAIL: string not found'

        self.logging.info('*** Test Complete: UOM maximum specified units > 10')

    
    def test_unit_number_mismatch(self):
        '''
        V5P2-SSYSREQ-22301

        Given a LCT with mismatch between number of units specified and the actual number of uom units
        When the user attempts to load the LCT
        Then the instrument reports an error
        '''
        self.logging.info('*** Test Start: UOM header number and unit blocks mismatch')
        
        #load invalid lcf to nfc tag
        assert self.overwrite_and_program_new_lot_file(LOT_HEADER_FILE,
                                                       NUMBER_UNIT_MISMATCH_1), 'Error programming new tag.'
        
        self.sleep(MINIMAL_PAUSE)
        
        #Start a patient test without details and insert a strip
        self.uom_setup_with_patient_user_setup()

        #Attempt to load the invalid LCT
        error_rsp_raw = self.uom_read_calibration_lot_file_with_error(expected_error="2217")

        error_rsp_string = error_rsp_raw.replace('\r', '').replace('\n', '')

        assert 'parsing failure' in error_rsp_string, 'FAIL: Lot parsing failure string not found'
        assert 'specified units (3) does not match actual units (2)' in error_rsp_string, 'FAIL: string not found'

        self.logging.info('*** Test Complete: UOM header number and unit blocks mismatch')

    
    def test_no_displayable_units(self):
        '''
        V5P2-SSYSREQ-22204

        Given a LCT will all units set not to be displayed
        When the user attempts to load the LCT
        Then the instrument reports an error
        '''

        self.logging.info('*** Test Start: UOM no displayable units')

        #load invalid lcf to nfc tag
        assert self.overwrite_and_program_new_lot_file(LOT_HEADER_FILE,
                                                       NO_DISPLAYABLE_UNITS), 'Error programming new tag.'
        
        self.sleep(MINIMAL_PAUSE)
        
        #Start a patient test without details and insert a strip
        self.uom_setup_with_patient_user_setup()

        #Attempt to load the invalid LCT
        error_rsp_raw = self.uom_read_calibration_lot_file_with_error(expected_error="2217")

        error_rsp_string = error_rsp_raw.replace('\r', '').replace('\n', '')

        assert 'parsing failure' in error_rsp_string, 'FAIL: Lot parsing failure string not found'
        assert 'invalid number of displayable units (0)' in error_rsp_string, 'FAIL: string not found'

        self.logging.info('*** Test Complete: UOM no displayable units')

    
    def test_uom_base_check_invalid_lcf(self):
        '''
        V5P2-SSYSREQ-22292

        Given a LCT with  'Unit of Measure - Unit' block for the first Unit Block of an assay ID doesn't have the multiplier set to '1' and the offset set to '0'.
        When the user attempts to load the LCT
        Then the instrument reports an error
        '''

        self.logging.info('*** Test Start: UOM invalid base unit')
    
        #load invalid lcf to nfc tag
        assert self.overwrite_and_program_new_lot_file(LOT_HEADER_FILE,
                                                       HEADER_BASE_CHECK), 'Error programming new tag.'
        
        self.sleep(MINIMAL_PAUSE)
        
        #Start a patient test without details and insert a strip
        self.uom_setup_with_patient_user_setup()

        #Attempt to load the invalid LCT
        error_rsp_raw = self.uom_read_calibration_lot_file_with_error(expected_error="2217")

        error_rsp_string = error_rsp_raw.replace('\r', '').replace('\n', '')

        assert 'parsing failure' in error_rsp_string, 'FAIL: Lot parsing failure string not found'
        assert 'the first unit is not the base unit' in error_rsp_string, 'FAIL: string not found'

        self.logging.info('*** Test Complete: UOM invalid base unit')

    
    def test_max_displayable_units(self):
        '''
        V5P2-SSYSREQ-22218

        Given a LCT with max displayed units > 6
        When the user attempts to load the LCT
        Then the instrument reports an error
        '''

        self.logging.info('*** Test Start: UOM displayed units > 6')

        #load invalid lcf to nfc tag
        assert self.overwrite_and_program_new_lot_file(LOT_HEADER_FILE,
                                                       MAX_DISPLAYABLE_UNITS), 'Error programming new tag.'
        
        self.sleep(MINIMAL_PAUSE)
        
        #Start a patient test without details and insert a strip
        self.uom_setup_with_patient_user_setup()

        #Attempt to load the invalid LCT
        error_rsp_raw = self.uom_read_calibration_lot_file_with_error(expected_error="2217")

        error_rsp_string = error_rsp_raw.replace('\r', '').replace('\n', '')

        assert 'parsing failure' in error_rsp_string, 'FAIL: Lot parsing failure string not found'
        assert 'error: ERROR_LOTFILE_INVALID' in error_rsp_string, 'FAIL: string not found'

        self.logging.info('*** Test Complete: UOM displayed units > 6')
    

    def test_uom_block_version(self):
        '''
        V5P2-SSYSREQ-22282
        V5P2-SSYSVRF-15946

        Given a LCT with a uom header version = 0
        When the user attempts to load the LCT
        Then the instrument reports an error
        '''

        self.logging.info('*** Test Start: UOM block version')
        #load invalid lcf to nfc tag
        assert self.overwrite_and_program_new_lot_file(LOT_HEADER_FILE,
                                                       HEADER_VERION_0_CHECK), 'Error programming new tag.'
        
        self.sleep(MINIMAL_PAUSE)
        
        #Start a patient test without details and insert a strip
        self.uom_setup_with_patient_user_setup()

        #Attempt to load the invalid LCT
        error_rsp_raw = self.uom_read_calibration_lot_file_with_error(expected_error="2217")

        error_rsp_string = error_rsp_raw.replace('\r', '').replace('\n', '')

        assert 'parsing failure' in error_rsp_string, 'FAIL: Lot parsing failure string not found'
        assert 'invalid header version (0)' in error_rsp_string, 'FAIL: Too many selectable units string not found'

        self.logging.info('*** Test Complete: UOM block version')
