'''
Created on 18 Sep 2018
@author: NHO
'''
from __future__ import absolute_import
import os
import tempfile

from datetime import datetime
from unittest import SkipTest

from framework.assay_general.constants import ANIM_MIN_WAIT
from framework.inr.base_test_inr import BaseTestInr

from framework.assay_general.Lot_File import LotFileFromDevice
from framework.assay_general.Optical_Cal_Values import OpticalCalValues
from framework.assay_general.TR_List import TestResultList
from framework.assay_general.TR_File import TestResultFile
from framework.assay_general.Audit_Log_Mes_File import AuditLogFile

KEY_PRESS_WAIT = ANIM_MIN_WAIT/3


class BaseTestInr_with_persistent_data(BaseTestInr):
    ''' This is the container class for the tests which test requirements
        relate to the test result file parameters.
        
        Nosetests run the tests in alphabetical order, so the tests are named to
        do the following:
        
        - Initialise the Device under test into a known base state
        - Initialise the Nosetest environment
        - Perform 1 or more tests, using the instrumented strip
        - Save the results for each test run in persistent shared memory for the following SRS Tests
        - Perform tests covering the SRS requirements which check the data from the preceding tests
    '''
    
    Lot_File = LotFileFromDevice()
    opt_cal_values = OpticalCalValues()
    test_result_sets = []


    def setup(self, expected_num_results=1):
        super(BaseTestInr_with_persistent_data, self).setup()
        self.expected_num_results = expected_num_results
        self.test_start_time = datetime.now()
    
    
    @classmethod
    def setup_class(cls):
        super(BaseTestInr_with_persistent_data, cls).setup_class()
        cls.test_result_sets = []
    
    
    def get_list_of_results(self):
        return TestResultList().get_list_of_results()
    
    
    def save_results_files(self):
        trsave_cmd = self.application.file_trsave()
        _serial_output = self.wait_for_serial_output("TYPE:tr, STATUS:OK_STATUS",
                                                     timeout=5,
                                                     wrapped_command=trsave_cmd)
        trlist = self.get_list_of_results()
        trSet = {}
        
        trlist.sort(reverse=True)
        
        test_result_set = trlist[0]
        self.logging.info("\n\nTest Results for {} are:\n\n".format(test_result_set))
        trSet["trFile"] = TestResultFile(test_result_set)
        
        self.logging.info("Fetching Audit Log Measurement file")
        trSet["auditLog"] = AuditLogFile("auditlog", trSet["trFile"].tst_sequence_number)
        
        self.test_result_sets.append(trSet)
    
    
    def verify_no_results_files_generated(self):
        trsave_cmd = self.application.file_trsave()
        _serial_output = self.wait_for_serial_output("File copied 0 records read, 0 written",
                                                     timeout=5,
                                                     wrapped_command=trsave_cmd)
        
        return True if _serial_output else False
    
    
    def check_result(self, check_failed_test, message, params, test_passed):
        if check_failed_test:
            self.logging.error(message.format(*params))
            return False
        return test_passed
    
    
    def srs_check_initialization(self, srs_id):
        test_passed = True
        
        test_passed = self.check_result(len(self.test_result_sets) != self.expected_num_results,
                                        "{}: SRS-Check: incorrect number of results: found {}, expected {}",
                                        (srs_id, len(self.test_result_sets), self.expected_num_results),
                                        test_passed)
        
        if not test_passed:
            raise SkipTest("Not enough Test Data")
    
    
    def read_the_lot_file(self):
        # Read the Lot_File Data
        self.Lot_File.read_lot_file()
        #self.sleep(inr_constants.ANIM_MIN_WAIT)
    
    
    def read_the_optical_calibration_data(self):
        # Get the Optical Cal Values from the EEPROM
        self.opt_cal_values.read_opt_cal_values()
        #self.sleep(inr_constants.ANIM_MIN_WAIT)
