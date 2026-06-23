'''
Created on 6 Sep 2018
based on tests_basic/test_bcr and test_edge_detect

@author: NHO
'''
from __future__ import absolute_import
import traceback
from datetime import datetime
from unittest import skip

from framework.inr.base_test_inr import BaseTestInr as BTInr
from framework.assay_general.constants import HOME_SCREEN_INDICATOR, LOT_FILE_ONE


ANIM_MIN_WAIT=1
MIN_LOG_ENTRIES=1000
MAX_LOG_ENTRIES=1000


class TestAuditLogEntries( BTInr ):

    audit_log_folder = "auditlog"

    def _get_list_audit_logs( self ):
        audit_log_list=[]
        try:
            file_print_cmd="file print {}\\audit.log".format( self.audit_log_folder )
            
            _serOut=self.wait_for_serial_output( "RSP:{TYPE:file, STATUS:OK_STATUS",
                                                  timeout=5,
                                                  wrapped_command=file_print_cmd,
                                                  verbose=False )
            
            audit_log_list=_serOut.replace( "\r", "" ).split( "\n" )
            
            # remove all lines which don't contain an audit log entry
            rmList=[]
            for idx, line in enumerate( audit_log_list ):
                if "|" not in line:
                    rmList.append( idx )
            
            rmList.reverse()
            for idx in rmList:
                _ignore=audit_log_list.pop( idx )
            
            len_audit_log = len(audit_log_list)
            self.logging.info("_get_list_audit_logs: {} Audit Log Entries found (max 50 shown) :".format( len_audit_log ))
            if len_audit_log > 50:
                for alEntry in audit_log_list[:25]:
                    self.logging.info("    :  {}".format( alEntry ))
                
                self.logging.info("    :  ...")
                
                for alEntry in audit_log_list[-25:]:
                    self.logging.info("    :  {}".format( alEntry ))
                
            else:
                for alEntry in audit_log_list:
                    self.logging.info("    :  {}".format( alEntry ))
                
        except:
            self.logging.info( "_get_list_audit_logs failure:\n{}".format( traceback.format_exc( 2 ) ) )
            return False
        
        return audit_log_list
    
    
    def _ensure_min_audit_logs_on_freya( self ):
        try:
            # get the current audit_logs
            audit_logs = self._get_list_audit_logs()
            
            # if there is already more than the minimum number of logs,
            # there are no extra needed
            num_of_extra_entries_reqd = max(MIN_LOG_ENTRIES - len(audit_logs), 0)
            
            # cause more audit logs
            # each selection and cancellation of patient test causes 3 log entries
            num_of_cycles = num_of_extra_entries_reqd / 3
            if num_of_extra_entries_reqd % 3 > 0: num_of_cycles += 1
             
            for idx in range( num_of_cycles ):
                self.logging.info(" ***** Loop {} of {}".format(idx+1, num_of_cycles))
                self._select_and_cancel_patient_test()
            
            self._confirm_min_1000_audit_logs()
            
        except:
            self.logging.info( "_ensure_min_audit_logs_on_freya failure:\n{}".format( traceback.format_exc( 2 ) ) )
            return False
        
        return True
    
    

    def _confirm_min_1000_audit_logs(self):
        al_list=self._get_list_audit_logs()
        
        assert al_list, "There was a problem getting the list of audit logs"
        
        len_msg="There was an unexpected number of audit_log entries: expected at least {}, actual {}"
        assert len(al_list) >= MIN_LOG_ENTRIES, len_msg.format( MIN_LOG_ENTRIES, len( al_list ) )
    
    
    def _confirm_max_1000_audit_logs(self):
        al_list=self._get_list_audit_logs()
        
        assert al_list, "There was a problem getting the list of audit logs"
        
        len_msg="There was an unexpected number of audit_log entries: expected at most {}, actual {}"
        assert len(al_list) <= MAX_LOG_ENTRIES, len_msg.format( MIN_LOG_ENTRIES, len( al_list ) )
    
    
    def test_00_FileSys_setup_audit_logs( self ):
        try:
            ''' This test creates and transfers the maximum allowed (dummy) lot files
                
                Following the transfer, the INR setup process is followed up to the
                point where the Lot Calibration file is not found, and a Manual Install
                is performed.
                
                Once the Manual Install is done, we will verify:
                   - that the required LOT Calibration file is present
                   - that one of the pre-existing lot files has been deleted
                   - that the file deleted was the "oldest" (first file written)
                
                There is currently no process to determine the "earliest access time"
            '''
            self.log_start('*** Test Start: test_00_FileSys_setup_audit_logs')
            
            # Log in
            self.do_login_user()
            
            assert self._ensure_min_audit_logs_on_freya(), "Failed to create the extra audit_logs required"
            
            # Cause more audit logs to be added
            self._select_and_cancel_patient_test()
            
            self._confirm_min_1000_audit_logs()
            
            self.logging.info( ".... Test Finish: test_00_FileSys_setup_audit_logs ....SUCCESS!" )
            
            
        except:
            self.logging.warning( traceback.format_exc( 2 ) )
            raise
    
    
    def test_srs_3106_min_audit_logs( self ):
        try:
            ''' This test creates and transfers the maximum allowed (dummy) lot files
                
                Following the transfer, the INR setup process is followed up to the
                point where the Lot Calibration file is not found, and a Manual Install
                is performed.
                
                Once the Manual Install is done, we will verify:
                   - that the required LOT Calibration file is present
                   - that one of the pre-existing lot files has been deleted
                   - that the file deleted was the "oldest" (first file written)
                
                There is currently no process to determine the "earliest access time"
            '''
            self.log_start('*** Test Start: test_srs_3106_min_audit_logs')
            
            self._confirm_min_1000_audit_logs()
            
            self.logging.info( ".... Test Finish: test_srs_3106_min_audit_logs ....SUCCESS!" )
            
            
        except:
            self.logging.warning( traceback.format_exc( 2 ) )
            raise
    
    
    '''This next test will fail - see JIRA Ticket POC-3785
       (https://bigorangetm.wellogic.com/browse/POC-3785)''' 
    @skip
    def test_srs_3107_max_audit_logs( self ):
        try:
            ''' This test creates and transfers the maximum allowed (dummy) lot files
                
                Following the transfer, the INR setup process is followed up to the
                point where the Lot Calibration file is not found, and a Manual Install
                is performed.
                
                Once the Manual Install is done, we will verify:
                   - that the required LOT Calibration file is present
                   - that one of the pre-existing lot files has been deleted
                   - that the file deleted was the "oldest" (first file written)
                
                There is currently no process to determine the "earliest access time"
            '''
            self.log_start('*** Test Start: test_srs_3107_max_audit_logs')
            
            self._confirm_max_1000_audit_logs()
            
            self.logging.info( ".... Test Finish: test_srs_3107_max_audit_logs ....SUCCESS!" )
            
            
        except:
            self.logging.warning( traceback.format_exc( 2 ) )
            raise
