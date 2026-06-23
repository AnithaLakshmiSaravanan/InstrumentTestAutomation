'''
Created on 7 Aug 2018

@author: AD

barcode reader requirement which covers SRS-3345,3346 and SRS-3347

'''
from __future__ import absolute_import
from framework.test.test import BaseTestCase

from framework.assay_general.constants import LEN_BARCODE_NR, LEN_TST_LOT_NR, LOT_FILE_NUMBER


class TestBcrNumber(BaseTestCase):
    '''This test extracts the BCR number and
    verify it as mentioned in following SRS.
    -SRS-3345 - The software shall be able to read a 16 digit numerical value from the barcode reader.
    -SRS-3346 - The software shall verify that the first three digits are '000' to accept it as lot file barcode.(not supported in dev code)
    -SRS-3347 - The software shall extract the 7-digit numerical value following the initial '000' as the lot number 
    for the strip.
    '''

    barcode_str = ''


    def test_read_barcode_srs3345(self):
        '''This test case verifies that length of barcode is 13 digit.'''
        self.logging.info(
            '***Test Start : verify the length of barcode digit')
        TestBcrNumber.barcode_str = self.get_bcr_string_from_payload()
        assert(len(TestBcrNumber.barcode_str) == LEN_BARCODE_NR), 'BARCODE LENGTH:WRONG'
        self.logging.info(
            '***Test Complete: verify the length of barcode digit')

  
    def test_read_barcode_srs3347(self):
        ''' verify the first 7-digit numerical value is same as the lot number for the strip.'''
        self.logging.info(
            '***Test Start :verify the 7-digit numerical value')
        assert((TestBcrNumber.barcode_str[:LEN_TST_LOT_NR]) == 
               LOT_FILE_NUMBER), 'BARCODE DOES NOT MATCH LOT FILE NUMBER'
        self.logging.info(
            '***Test Complete :verify the 7-digit numerical value')
    
