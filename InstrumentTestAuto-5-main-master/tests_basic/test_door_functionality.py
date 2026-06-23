'''
Created on 9 Feb 2017

@author: LM

Smoketest for barcode read functionality

'''
from __future__ import absolute_import
from framework.assay_general.base_test_general import BaseTestGeneral


class TestDoorFunctionality(BaseTestGeneral):


    @classmethod
    def teardown_class(cls):
        super(TestDoorFunctionality, cls).teardown_class(format_sd=False)
    
    
    def test_door_functionality(self):
        '''This tests assesses the door open and close functionalities
           This tests passes if the instrument sends the correct event
           following an open or close door actuation

        '''

        self.logging.info('*** Test Start: close door command')

        def check_open_door():
            return self._open_the_door()

        def check_close_door():
            return self._close_the_door()

        def check_door_loop():

            assert check_open_door(), 'door failed to open'
            assert check_close_door(), 'door failed to close'

        self._close_the_door(wait_for_a_response=False)

        for i in range(5):
            msg = '*** Repeat Test Loop Number: {!s} ***'.format(i + 1)
            self.logging.info(msg)
            check_door_loop()
            self.sleep(1)
