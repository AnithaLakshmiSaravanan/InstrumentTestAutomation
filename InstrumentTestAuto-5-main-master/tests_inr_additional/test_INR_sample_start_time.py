'''
Created on 15 Nov 2018/3 Feb 2019

Test to verify INRP 083 - The instrument shall abort the test and indicate an error if Ts is not found
and the time elapsed since the start of data collection is greater than 7.5 seconds. 

Note: Ts is the initial fall in signal indicating arrival of sample and is caused by sample starting
to move into the measurement chamber.

Ref: S-RD-DOUT-00080

@author: LM/TP

'''

from __future__ import absolute_import
from framework.assay_general.TR_List import TestResultList
from framework.assay_general.TR_File import TestResultFile
from framework.assay_general.Audit_Log_Mes_File import AuditLogFile
from framework.inr.calculations import BaseTestCalculations

from framework.inr.inr_constants import CONSTANT_DIGIPOT_VALUES, CONSTANT_INR_TIMES
from framework.assay_general.constants import AUDITLOG, WHOLE_BLOOD_FILTER, ERROR_CODE_NO_FILL_DETECTED


class TestInrTS(BaseTestCalculations):
    
        
    @staticmethod
    def _verify_test_error_code():
        """ A test result file is interpreted as invalid if testErrorCode is non-zero.
            :return: true if last test result is invalid
        """
        
        # Step 1, 8 and 14.
        
        tr_list = TestResultList().get_list_of_results()
        tr_list.sort(reverse=True)
        test_result_set = tr_list[0]

        tr_file = TestResultFile(test_result_set)

        return tr_file.tst_error_code == int(ERROR_CODE_NO_FILL_DETECTED)
    
    
    def _parse_auditlog_file(self):
    
        # Get the latest .MES file from the logfiles directory and extract test results.
        # Steps 2 - 6 and step 13.

        MES_file_name = self.get_highest_MES_file_name()

        FS = AuditLogFile(AUDITLOG, MES_file_name)
        
        TS_index = FS.get_int('scanIndexAt_TS')
        scan_index = FS.get_int('scanIndex')
        
        self.logging.info('ScanIndex at Ts is: {}'.format(TS_index))
        self.logging.info('Scans recorded: {}'.format(scan_index))
        # Note: scan index 74 is scan number 75 as it starts counting from 0.
        return (TS_index == 0 and scan_index == 74)
            

    def test_INR_TS(self):
        '''INR Simulated System Test, TS not found

        This test steps through the INR process with a changed
        illumination profile which results in TS not being found,
        This triggers an error.

        The Test requires an instrumented device and strip.

        The strip detect sample detect and fluid detect points are controlled
        via the Pi breakout, the Strip used has a scanned image of the strip
        for edge detect and a barcode for the read.

        The UI is driven via the console touch command.

        This test could be read as::

            Given the UUT is ready to measure INR 
            When a sample is applied
            When the door is closed 
            When the fluid detects are triggered 
            When a changed illumination profile is given
            Then TS is not detected and an error is triggered

        .. note:: This test does not validate the actual result it merely
                  registers that a result was returned.


        '''

        self.logging.info(
            '*** Test Start: Verifying TS not found.')
        
        # Step 1 - inr_setup_no_patient to clear_error_and_complete_to_end
        # Run inr sequence with a flat illumination profile.
        self.inr_setup_no_patient(initial_drop = False)

        verdict = self.run_inr_sequence_with_ohct(
            CONSTANT_DIGIPOT_VALUES, CONSTANT_INR_TIMES, WHOLE_BLOOD_FILTER)
        
        # Clot Time result is nan as TS is not found
        assert not verdict, 'INR generated a result.'
        
        # Clear error 2508
        self.clear_error_and_complete_to_end()
        
        # Steps 2 - 6 and step 13.
        # If TS is not found: index at TS should be 0 and only 75 scans should be recorded (7.5s)
        assert self._parse_auditlog_file(), 'FAIL: Scan Index at TS is not 0 or 75 scans were not recorded.'
        
        # Step 7 and steps 9 - 12.
        # Extracting spectro data, creating spdg.csv file and calculating running average.
        # Calculating TS from spectro data - expecting False as TS should not be found.
        assert not self.verify_TS(), 'FAIL: TS was found.'
        
        # Step 8 - verifying error code 2508 (ERROR_NO_FILL_DETECTED)
        # Verify ErrorCode is 2508 in Test Result File
        test_error_code = self._verify_test_error_code()
        
        assert test_error_code, 'FAIL: ErrorCode = 2508 not found.'

        self.logging.info(
            '*** Test Complete: Verifying TS not found.')
