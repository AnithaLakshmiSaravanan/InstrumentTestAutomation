'''
Created on 9 Feb 2017

@author: LM

Smoketest for barcode read functionality

'''

from __future__ import absolute_import
from framework.test.test import BaseTestCase
from framework.application import application
from .basic_constants import CURRENT_PART_BARCODE



class TestBcrRead(BaseTestCase):

    @classmethod
    def teardown_class(cls):
        super(TestBcrRead, cls).teardown_class(format_sd=False)

    def test_read_bcr(self):
        '''This tests assesses the barcode read functionality

           This tests passes if the console output captures a barcode
           number on each loop that matches that of the strip insterted.
        '''

        self.logging.info('*** Test Start: Barcode Read Console Command Test')

        def read_bcr_loop():

            assert self.wait_for_serial_output(
                CURRENT_PART_BARCODE,
                test_step=False,
                error_condition='XMSG_BARCODE_MISREAD',
                wrapped_command=application.bcr_read
            ), 'Barcode did not read or was incorrect'

        for i in range(10):
            msg = '*** Repeat Test Loop Number: {!s} ***'.format(i + 1)
            self.logging.info(msg)
            read_bcr_loop()
            self.sleep(1)
