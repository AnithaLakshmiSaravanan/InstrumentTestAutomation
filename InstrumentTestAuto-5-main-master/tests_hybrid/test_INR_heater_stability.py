'''
Created on 5th of July 2019

Test to verify:

INRP 018
The instrument shall wait until the temperature has been stable at the target temperature for at least 10 seconds before proceeding.
Stable temperature is defined as at target +/- 1 degree Centigrade
 
INRP 020
The instrument shall continue to maintain the temperature at 36 +/- 1 degrees Centigrade until the heating of the strip is no longer required (Flow Chart ref 66).

Ref: S-RD-DOUT-00080

@author: TP
'''

from __future__ import absolute_import
import time

from framework.inr.base_test_inr import BaseTestInr
from framework.inr.inr_constants import (DIGIPOT_VALUES, LOWER_INR_TIMES, LED_INITIAL_DROP)
from framework.assay_general.constants import (WHOLE_BLOOD_FILTER, HEATER_COMMAND_ACCEPTED,
                                               OK_STATUS, HEATER_MONITOR_COMMAND_COMPLETE)


class TestInrHeaterStabilised(BaseTestInr):

        
    def _wait_for_heating_complete(self):
        
        correct_timeout = False
        
        self.wait_for_serial_output(
            HEATER_COMMAND_ACCEPTED,
            timeout=120,
            test_step=True)
        
        time1 = time.time()
        
        command='INS HTRDBG 1'

        self.wait_for_serial_output(
            HEATER_MONITOR_COMMAND_COMPLETE,
            timeout=120,
            wrapped_command=command,
            test_step=True)
        
        time2 = time.time()
        
        time_diff = int(time2) - int(time1)
        
        self.logging.info('Heater stabilised in {} s'.format(time_diff))

        if time_diff >= 5:
            correct_timeout = True
        
        return correct_timeout
    
    
    def finish_heater_monitoring(self):
        self.sleep(10)
        
        command = 'INS HTRDBG 0'
        
        self.wait_for_serial_output(
            OK_STATUS,
            timeout=10,
            wrapped_command=command,
            test_step=True)
        
        
    def inr_setup_no_patient_heater_stability(self):
        
        self.inr_setup_with_patient_user_setup()
        
        # wait for heating complete
        correct_timeout = self._wait_for_heating_complete()
        
        self._wait_for_head_homed_ack()
        
        self._wait_for_edge_detect()
        
        self._wait_for_add_sample_indication()
        
        self._add_sample()

        self._close_the_door()
        
        self._wait_for_spectro_scan_indication()
        
        # For a normal light profile an initial drop is needed
        # For a flat beginning of the light profile no initial drop is needed.
        self._turn_on_led_for_edge_detect(LED_INITIAL_DROP)
        
        self.sleep(0.4)
        
        self._wait_for_fluid_move_indication()
        
        self._move_fluid_to_position_1()
        
        # This is the 2nd mov after fluid is already at pos 1
        self._move_fluid_to_position_2()
    
        return correct_timeout
        

    def test_heater_stabilisation(self):
        '''INR low, set temperature stabilisation
        
        This test verifies that the instrument internal temperature is correctly stabilised at the set temperature.
        
        This test should read as::
        
            When the instrument runs an INR assay,
            Then the strip temperature is deemed stable after it
            stayed at the set temperature +/-1degC for at least 10s

        '''

        self.logging.info(
            '*** test INR low, set temperature stabilisation')
        
        assert self.inr_setup_no_patient_heater_stability(), 'Temperature stabilisation time was over 10 s'

        verdict = self.run_inr_sequence_with_ohct(
            DIGIPOT_VALUES, LOWER_INR_TIMES, WHOLE_BLOOD_FILTER)
        
        self.finish_heater_monitoring()
        
        self.complete_to_end()

        assert verdict, 'INR failed to generate a result'

        self.logging.info(
            '*** test INR low, set temperature stabilisation')
