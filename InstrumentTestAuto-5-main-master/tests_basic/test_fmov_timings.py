'''
Created on 15 May 2018

@author: jgf
'''

from __future__ import absolute_import

import re

from framework.GPIO.gpio_constants import interface_board
if interface_board == 'inr':
    from framework.inr.base_test_inr import BaseTestInr as FMOV_BASE_CLASS  # @UnusedImport
elif interface_board == 'immuno':
    from framework.assay_general.base_test_general import BaseTestGeneral as FMOV_BASE_CLASS  # @Reimport
else:
    assert False, 'ERROR: Interface Board {} not specified by config, quitting!'.format(interface_board)

from framework.assay_general.constants import (XMSG_COMMAND_COMPLETE, XMSG_SAMPLE_UNDETECTED, XMSG_FMOVE_CMPLT,
                                               SAMPLE_DETECTED_ACK)


COMMAND_ACCEPTED = 'COMMAND_ACCEPTED'
FLLOG_OK = 'TYPE:FLLOG, STATUS:OK_STATUS'
FORCED_DELAY_2_SECS = 2
FORCED_DELAY_5_SECS = 5


class TestFmovTimings(FMOV_BASE_CLASS):
    
    def setup(self):
        super(TestFmovTimings, self).setup()
        self.logging.debug("TestFmovTimings.setup()")
        self.fl_logging = False
    

    @classmethod
    def setup_class(cls):
        if interface_board == "inr":
            FMOV_BASE_CLASS.setup_class()
        else:
            FMOV_BASE_CLASS.setup_class(assay="inr")


    @classmethod
    def teardown_class(cls):
        super(TestFmovTimings, cls).teardown_class(format_sd=False)


    def test_FMOV_timings(self):
        '''

        '''
        def wait_for(wait_for, cmd=None, timeout=15):
            output = self.wait_for_serial_output(
                wait_for,
                timeout=timeout,
                test_step=True,
                wrapped_command=cmd,
                verbose=True
            )

            return output


        def get_timings(output):
            REGEXP_MOV_TIMING = r'NAME:XMSG_FMOVE_CMPLT, PAYLOAD:{CH:\d+,T:([0-9.]+),PV:[0-9.]+}}'
            match = re.search(REGEXP_MOV_TIMING, output)
            assert match, "Did not find FMOVE completion message"
            time_value = float(match.group(1))
            self.logging.info("Time value: {}".format(time_value))

            return time_value


        def set_fluid_logging_status(status_flag):
            cmd = 'INS FLLOG {}'.format(status_flag)
            wait_string = FLLOG_OK
            wait_for(wait_string, cmd)
            self.sleep(0.2)
            self.fl_logging = status_flag


        def turn_on_fluid_logging():
            '''
                This function is provided for future debug purposes.
                Enabling FLLOG floods the Serial link with a LOT of
                logs - also causing issues.
                
                As a result, this isn't called in the checked in code.
            '''
            set_fluid_logging_status(1)


        def turn_off_fluid_logging():            
            set_fluid_logging_status(0)


        def update_sample_type_contact_thresholds(contact_number):
            cmd = self.application.update_sample_type_contact_thresholds(contact_number, 1, 2.3, 2.4)
            wait_string = 'STATUS:OK_STATUS'
            wait_for(wait_string, cmd)

        self.wait_for_serial_output(XMSG_SAMPLE_UNDETECTED, timeout=10, test_step=True,
                                    wrapped_command=self.strip.insert_strip())

        self.sleep(2)
        
        try:
            cmd = self.application.set_strip_config(4)
            wait_string = 'STATUS:OK_STATUS'
            wait_for(wait_string, cmd)

            for i in [0, 5, 3, 2]:
                update_sample_type_contact_thresholds(i)
    
            self.sleep(2)

            # Bladder home
            self.simulate_strip_movements_until_log_event(XMSG_COMMAND_COMPLETE, 20,
                                                          initial_command=self.application.fluid_move(15, 0))

            self.sleep(2)

            # Bladder down
            self.simulate_strip_movements_until_log_event(XMSG_COMMAND_COMPLETE, 20,
                                                          initial_command=self.application.fluid_move(15, 1, 60))

            self.sleep(2)

            self.wait_for_serial_output(SAMPLE_DETECTED_ACK, timeout=10, test_step=True,
                                        wrapped_command=self.strip.add_sample())

            # Move fluid to first contact
            self.wait_for_serial_output(COMMAND_ACCEPTED, timeout=15, test_step=True,
                                        wrapped_command='INS FMOV 1 2 0.5 10')

            self.sleep(FORCED_DELAY_2_SECS)

            output = self.wait_for_serial_output(XMSG_FMOVE_CMPLT, timeout=10, test_step=True,
                                        wrapped_command=self.strip.fluid_position_1_chan_1())

            measured_values = get_timings(output)
            response_time = measured_values - FORCED_DELAY_2_SECS
            msg = '*** response time position 1: {!s}'.format(response_time)
            self.logging.info(msg)
            assert response_time < 0.5, 'position 1 response time exceeds tolerance'

            # test output for time value here
            # Move fluid to second contact
            output = self.wait_for_serial_output(COMMAND_ACCEPTED, timeout=15, test_step=True,
                                                 wrapped_command='INS FMOV 1 3 0.5 10')

            self.sleep(FORCED_DELAY_5_SECS)

            output = self.wait_for_serial_output("Fluid Ctrl Master", timeout=10, test_step=True,
                                                 wrapped_command=self.strip.fluid_position_2_chan_1())

            measured_values = get_timings(output)
            response_time = measured_values - FORCED_DELAY_5_SECS
            msg = '*** response time position 2: {!s}'.format(response_time)
            self.logging.info(msg)
            assert response_time < 0.5, 'position 2 response time exceeds tolerance'
            
        finally:
            self._remove_a_strip()
            if self.fl_logging: turn_off_fluid_logging()

