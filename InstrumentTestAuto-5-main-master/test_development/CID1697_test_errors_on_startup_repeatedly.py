'''
Created on 14 July 2022

@author: Nick Holt

'''
from __future__ import absolute_import
from parameterized import parameterized
from framework.test.test import BaseTestCase



class TestRepeatedMeterStartupAndBaseCaseInitialisation(BaseTestCase):

    @classmethod
    def setup_class(cls, nfc_tag='', nfc_fail_hard=False):
        pass
    
    @classmethod
    def teardown_class(cls, format_sd=True):
        pass
    
    def teardown(self):
        pass
    
    def setup(self):
        self.uut_powered_on = False
        BaseTestCase.setup(self)

    
    @parameterized.expand([(x,) for x in range(50)])
    def test_meter_startup(self, loop_id):
        '''
            This test simply restarts the Meter with the Format SD Card request in place
            and uses a random number (based on time_t) to occasionally throw an error.
            
            This is to test the SD Card Format Failure recovery process 
        '''
        self.logging.info(
            '*** Test Start {}: Meter Startup and BaseCase Initialisation'.format(loop_id))
        
        BaseTestCase.last_serial_data = None
        output = self.power_on_uut()

        '''Verify hardware version'''
        self.spdg_data_if.setup()
        
        BaseTestCase.power_off_uut()
        
        assert output, "Power On UUT failed ... needs further checking"
        
        self.logging.info(
            '*** Test Complete {}: Meter Startup and BaseCase Initialisation'.format(loop_id))
