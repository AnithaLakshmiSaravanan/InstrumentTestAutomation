'''
Created on 15 Oct 2019

@author: MPG

Smoketest for nfc programmer

'''
from __future__ import absolute_import
from framework.test.test import BaseTestCase
from framework.nfc.nfc_device import NfcParams

class TestNfcProgrammer(BaseTestCase):

    
    @classmethod
    def setup_class(cls, nfc_tag='', nfc_fail_hard=False):
        pass

    @classmethod
    def teardown_class(cls):
        cls.cleanup_serial()
    
    
    def test_nfc_programmer(self):
        '''This tests assesses the nfc tag programmer 
           This tests passes if the programmer successfully formats, writes and reads from a tag
        '''
        self.generate_lcf_bin_files(file_path="covid_binaries/covid_sero/Master_Covid_Sero_1000243.lct")
        target_port = NfcParams.nfc_port
        new_tag_data_file = "valid_covid_sero_tag_1000243.txt"
        sec_tag_data_file = "valid_inr_tag_1000243.txt"
        
        self.logging.info('*** Test NFC Programmer - Start')
        
        self.logging.info('********************************************************************************')
        test_name = 'Test NFC Programmer 1/8: Assigning com port'
        self.logging.info('*** {}'.format(test_name))
        result = self.initialize_nfc()
        
        if not result:
            self.logging.warning("No COM Port for NFC: Assuming NFC module missing")
            return
        
        self.logging.info('NFC result = {}'.format(result))
        # add list of available ports here. 

        self.logging.info('********************************************************************************')
        test_name = 'Test NFC Programmer 2/8: Check NFC module comms (sleep command)'
        self.logging.info('*** {}'.format(test_name))
        result = self.program_nfc_tag('s')
        self.logging.info('NFC result = {}'.format(result))
        assert result, "Error during {}".format(test_name)

        self.logging.info('********************************************************************************')
        test_name = 'Test NFC Programmer 3/8: Format tag command'
        self.logging.info('*** {}'.format(test_name))
        result = self.program_nfc_tag('f')
        self.logging.info('NFC result = {}'.format(result))
        assert result, "Error during {}".format(test_name)

        self.logging.info('********************************************************************************')        
        test_name = 'Test NFC Programmer 4/8: Write CoVid tag command'
        self.logging.info('*** {}'.format(test_name))
        result = self.program_nfc_tag('w', new_tag_data_file)
        self.logging.info('NFC result = {}'.format(result))
        assert result, "Error during {}".format(test_name)

        self.logging.info('********************************************************************************')
        test_name = 'Test NFC Programmer 5/8: Verify CoVid tag command (tag read vs expected)'
        self.logging.info('*** {}'.format(test_name))
        result = self.program_nfc_tag('v', new_tag_data_file)
        self.logging.info('NFC result => {}'.format(result))
        assert result, "Error during {}".format(test_name)

        self.logging.info('********************************************************************************')
        test_name = 'Test NFC Programmer 6/8: Format tag command'
        self.logging.info('*** {}'.format(test_name))
        result = self.program_nfc_tag('f')
        self.logging.info('NFC result = {}'.format(result))
        assert result, "Error during {}".format(test_name)

        self.logging.info('********************************************************************************')        
        test_name = 'Test NFC Programmer 7/8: Write INR tag command'
        self.logging.info('*** {}'.format(test_name))
        result = self.program_nfc_tag('w', sec_tag_data_file)
        self.logging.info('NFC result = {}'.format(result))
        assert result, "Error during {}".format(test_name)

        self.logging.info('********************************************************************************')
        test_name = 'Test NFC Programmer 8/8: Verify INR tag command (tag read vs expected)'
        self.logging.info('*** {}'.format(test_name))
        result = self.program_nfc_tag('v', sec_tag_data_file)
        self.logging.info('NFC result => {}'.format(result))
        assert result, "Error during {}".format(test_name)
        
        self.logging.info('*** Test NFC Programmer - End')
