"""
Testing numdisplay command
Created on 09 June 2023
@author: DKN

"""
from __future__ import absolute_import
import re
from parameterized import parameterized
from framework.immuno.base_test_immuno import BaseTestCase
from framework.assay_general.constants import OK_STATUS

# Define tests which use static parameters
test_params = [
   
    ("V5P2-SSYSREQ-22360 Test 1", (6.3124, 3, 1), '6.3'),
    ("V5P2-SSYSREQ-22360 Test 2", (6.31245678, 3, 1), '6.3'),
    ("V5P2-SSYSREQ-22360 Test 3", (6.31245678, 1, 2), '6'),
    ("V5P2-SSYSREQ-22360 Test 4", (6.31245678, 4, 4), '6.312'),
    ("V5P2-SSYSREQ-22360 Test 5", (631.24, 3, 1), '631'),
    ("V5P2-SSYSREQ-22360 Test 6", (631.245678, 3, 1), '631'),
    ("V5P2-SSYSREQ-22360 Test 7", (631.245678, 1, 2), '600'),
    ("V5P2-SSYSREQ-22360 Test 8", (631.245678, 4, 4), '631.2'),
    ("V5P2-SSYSREQ-22360 Test 9", (631.245678, 5, 4), '631.25'),
    ("V5P2-SSYSREQ-22360 Test 10", (6.35, 3, 1), '6.4'),
#bug tests
    ("POCBUG-1873 Test 1", (45.526481628417969, 4, 2), '45.53'),
    ("POCBUG-1873 Test 2", (45.526481628417969, 3, 1), '45.5'),
    ("POCBUG-1873 Test 3", (45.526481628417969, 3, 0), '46'),
    ("POCBUG-1873 Test 4", (12345678.12345678, 6, 2), '12345700'),
    ("POCBUG-1873 Test 5", (12345678.12345678, 5, 2), '12346000'),
    ("POCBUG-1873 Test 6", (12345678.12345678, 4, 2), '12350000'),
    ("POCBUG-1873 Test 7", (123.12567899, 5, 2), '123.13'),
    ("POCBUG-1873 Test 8", (1.2356789, 5, 2), '1.24'),
    ("POCBUG-1873 Test 9", (1234567.1254, 5, 2), '1234600'),
    ("POCBUG-1873 Test 10", (3.125699, 5, 2), '3.13'),
    ("POCBUG-1873 Test 11", (3.125699, 5, 1), '3.1'),
    ("POCBUG-1873 Test 12", (3.125699, 4, 3), '3.126'),
    ("POCBUG-1873 Test 13", (3.125699, 4, 2), '3.13'),
    ("POCBUG-1873 Test 14", (3.125699, 4, 1), '3.1'),
    ("POCBUG-1873 Test 15", (3.125699, 3, 3), '3.13'),
    ("POCBUG-1873 Test 16", (3.125699, 3, 2), '3.13'),
    ("POCBUG-1873 Test 17", (3.125699, 3, 1), '3.1'),
    ("POCBUG-1873 Test 18", (3.125699, 3, 0), '3'),
    ("POCBUG-1873 Test 19", (99.4992, 6, 4), '99.4992'),
    ("POCBUG-1873 Test 20", (99.4992, 5, 4), '99.499'),
    ("POCBUG-1873 Test 21", (99.4992, 5, 3), '99.499'),
    ("POCBUG-1873 Test 22", (99.4992, 5, 2), '99.50'),
    ("POCBUG-1873 Test 23", (0.001, 5, 3), '0.001'),
    ("POCBUG-1873 Test 24", (0.001, 5, 2), '0.00'),
    ("POCBUG-1873 Test 25", (0.0015, 5, 4), '0.0015'),
    ("POCBUG-1873 Test 26", (0.0015, 5, 3), '0.002'),
    ("POCBUG-1873 Test 27", (0.0015, 5, 2), '0.00'),
    ("POCBUG-1873 Test 28", (0.00005, 6, 5), '0.00005'),
    ("POCBUG-1873 Test 29", (0.00005, 6, 4), '0.0001'),
    ("POCBUG-1873 Test 30", (1.12345, 5, 4), '1.1235'),
    ("POCBUG-1873 Test 31", (1.12345, 4, 3), '1.123'),
    ("POCBUG-1873 Test 32", (1.12345, 3, 2), '1.12'),
    ("POCBUG-1873 Test 33", (1.12345, 2, 1), '1.1'),
    ("POCBUG-1873 Test 34", (1.12345, 1, 0), '1'),
    ("POCBUG-1873 Test 35", (1.12345, 2, 0), '1'),
    ("POCBUG-1873 Test 36", (1.12345, 3, 0), '1'),
    ("POCBUG-1873 Test 37", (99.505, 5, 3), '99.505'),
    ("POCBUG-1873 Test 38", (99.505, 5, 2), '99.50'),
    ("POCBUG-1873 Test 39", (1234567.6, 6, 1), '1234570'),
    ("POCBUG-1873 Test 40", (1234567.6, 6, 0), '1234570')

    
]

class TestInstrumentRounding(BaseTestCase):
    """
    Test to verify API command numdisplay
     V5P2-SSYSVRF-16018 
     V5P2-SSYSREQ-22360
    """

    def build_cmd_string(self, testNum, sigFigures, decimals):
        #Extract parameters and build command
        return 'dev numdisplay {} {} {}'.format(testNum, sigFigures, decimals)
    
    @parameterized.expand(test_params)
    def test_rounding_truncating(self, _test_purpose, cmd_args, expected_result):

        self.logging.info('TEST START: {}'.format(_test_purpose))

        #Build command
        cmd = self.build_cmd_string(*cmd_args)
        #Run command
        output = self.wait_for_serial_output(wait_for_value=OK_STATUS,
                                    test_step=True,
                                    wrapped_command=cmd)
        
        self.logging.debug('output: {}'.format(output))
        result = {}
        result = output.split('\n')

        string_value = ''

        #Find the string value reported in instrument response
        for index, string in enumerate(result):
                m = re.match('String Value:(.*)', string)
                if m:
                    string_value = m.group(1).replace(' ','')
                    self.logging.debug('Found string value: {}'.format(string_value))
                    break 
                
        #Verify that the found string value matches the expected value
        assert string_value == expected_result, "FAIL: String value {} does not match expected result {}".format(string_value, expected_result) 
        self.logging.info('TEST END: {}'.format(_test_purpose))
