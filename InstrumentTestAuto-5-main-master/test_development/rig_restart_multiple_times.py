'''
Created on 29th November 2018
based on tests_basic/test_bcr and test_edge_detect

@author: NHO
'''
from __future__ import absolute_import
from framework.config.system import CONFIG
from framework.inr import inr_constants
from framework.assay_general import constants
from framework.inr.base_test_inr import BaseTestInr
from framework.hardware import hardware


XMSG_COMMAND_COMPLETE = constants.XMSG_COMMAND_COMPLETE
OCCONFIG_COMPLETE = constants.OCCONFIG_COMPLETE
HARDWARE_INIT_COMPLETE = constants.HARDWARE_INIT_COMPLETE

EDGE_DETECT_LEFT_EDGE = inr_constants.EDGE_DETECT_LEFT_EDGE
EDGE_DETECT_RIGHT_EDGE = inr_constants.EDGE_DETECT_RIGHT_EDGE

STATUS_OK_STATUS = "STATUS:OK_STATUS"

MAX_SYSTEM_STARTUP_TIMEOUT = CONFIG.getint( 'SERIAL_COMMS', 'MAX_SYSTEM_STARTUP_TIMEOUT' )

NUM_OF_LOOPS_TO_PERFORM = 100

fitlinxx_failure = 0
loops_done = 0


class TestRigRestartCheck(BaseTestInr):
    '''
       This is a test which restarts the target multiple times in quick succession,
       the aim was to test Fitlinxx networking, and force an intermittent error.
       
       This is a "development" script, and not for use as in production verification
       role.
    '''

    def __init__(self):
        super(TestRigRestartCheck, self).__init__()
        self.logging.debug("TestRigRestartCheck.__init__()")
        self.loop_count = NUM_OF_LOOPS_TO_PERFORM
        self.fitLinxx_error = "WARN: FLX RECOVERY: --IRRECOVERABLE--, DISCONNECTING network"
    
    
    def _power_cycle_uut(self):
        '''Powers on the UUT
            
            :return: console output
        
        '''
        complete_output = bytearray()
        
        # Ensure the buffer is clear
        self.get_serial_buffer()
        hardware.power_on_uut()
        
        try:
            output=self.wait_for_serial_output( 
                HARDWARE_INIT_COMPLETE, timeout=10, test_step=False)
        except:
            output = False
        
        self.logging.info("_power_cycle_uut:: output = {}".format(output))
        if not output:
            # probably because the rig was already powered on
            hardware.power_off_uut()
            self.sleep(1.0)
            
            hardware.power_on_uut()
            output=self.wait_for_serial_output( 
                HARDWARE_INIT_COMPLETE, timeout=10)
        
        complete_output += output
        
        state_startup_exit = 'MEAS_STATE_STARTUP -> MEAS_STATE_'
        output=self.wait_for_serial_output( 
            state_startup_exit,
            timeout=MAX_SYSTEM_STARTUP_TIMEOUT )
        
        # adjust the timeout depending on the type of build in place
        # Release_CI goes through a Startup Self-Test
        login_screen_timeout = MAX_SYSTEM_STARTUP_TIMEOUT
        
        if output:
            complete_output += b"\n" + output
            
            output=output.replace(b"\r", "")
            outList = output.split(b"\n")
            for line in outList:
                if state_startup_exit in line:
                    if "MEAS_STATE_SELF_TEST" in line:
                        login_screen_timeout *= 4
                        break
        
        output=self.wait_for_serial_output( 
            'SCRN_LOGIN1',
            timeout=login_screen_timeout )
        
        if output: complete_output += b"\n" + output
        
        return (self.fitLinxx_error not in complete_output)
    
    
    def _restart_loop(self):
        
        try:
            assert self._power_cycle_uut(), "-"
        except AssertionError:
            self.logging.error("Failure detected during rig power cycle!")
            return False
        
        return True
    
    
    def do_check_fitlinxx_power_cycle(self):
        '''This tests assesses the rig power cycle
        
           This tests passes if rig starts to the login screen
           with no detected fitlinxx error on each loop.
        '''
        global fitlinxx_failure
        
        if not self._restart_loop():
            fitlinxx_failure += 1
        self.sleep(0.5)
    
    
    def test_00_rig_restart_setup(self):
        ''' This test combines extended Barcode reading, NFC Lot Card reading, and Edge Detect
            
            This test always passes - it's a setup for the following checks.
            This is done to ensure that all tests complete, and all results are clearly displayed
        '''
        global loops_done
        self.logging.info(".... Test Start: test_00_rig_sanity_setup ....")
        
        for i in range(self.loop_count):
            msg = '*** Repeat Test Loop Number: {!s} ***'.format(i + 1)
            self.logging.info(msg)
            loops_done += 1
            
            self.do_check_fitlinxx_power_cycle()
    
    
    def test_01_fitlinxx_error_check(self):
        self.logging.info(".... Test Start: test_01_fitlinxx_error_check ....")
        msg = "There were {} failures, out of {}, reading the Barcode".format(fitlinxx_failure,
                                                                              loops_done)
        assert fitlinxx_failure == 0, msg
        
        self.logging.info(".... Test Success: test_01_fitlinxx_error_check : Loops done: {}....".format(loops_done))
