'''
Created on 23 Aug 2018

@author: NHO
'''
from __future__ import absolute_import
from framework.test.nottest import nottest

from framework.test.test import BaseTestCase
from framework.assay_general.Serial_Output import SerialOutput
from framework.assay_general import constants

FILE_STATUS_OK_INDICATOR = constants.FILE_STATUS_OK_INDICATOR

@nottest
class AuditLogList(SerialOutput):
    '''
        This class extends the cleaned serial output from the "file dir auditlog"
        command, provides a list of available test results files.
        The list will contain no duplicate entries.
    '''
    def __init__(self):
        command = 'FILE DIR AUDITLOG'
        allStr = BaseTestCase.wait_for_serial_output(FILE_STATUS_OK_INDICATOR, 
                                                     timeout=60,
                                                     test_step=True,
                                                     error_condition='ERROR_FILE_OPEN_FAIL',
                                                     wrapped_command=command)
        
        super(AuditLogList, self).__init__(allStr)
        self._extract_results_list()
    
    
    def _extract_results_list(self):
        alset = set([])
        
        all_str = self.serial_string
        
        auditLogList = all_str.split("\n")
        
        for line in auditLogList:
            if ".MES" in line:
                token_list = line.split("B)")
                mes_file = token_list[1].strip()
                mes_file = mes_file.split(".")
                mes_file_nr = mes_file[0]
                alset.add(int(mes_file_nr))
        
        self.auditlog_list = list(alset)
    
    
    def get_list_of_results(self):
        return self.auditlog_list

