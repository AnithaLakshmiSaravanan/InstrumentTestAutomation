'''
Created on 5 Oct 2021

@author: NickHolt
'''
from __future__ import absolute_import
import io
import re
import traceback

from .calibrate_base_class import CalibrateInrBase
from .ini_file_interface import ini_file_updater

from framework.GPIO.GPIO import LOGGING as GpioLogger
from framework.assay_general.constants import ( WHOLE_BLOOD_FILTER )
from framework.inr.inr_constants import ( DIGIPOT_VALUES, LOWER_INR_TIMES, LED_AS_WHITE_VALUE)
from framework.inr.base_test_inr import BaseTestInr
from framework.logger.logger import add_stream_handler, remove_stream_handler

INR_LED_PATTERN = re.compile(r'.*Set L.E.D. channel: 24 output to:\s*(\d+)\s*.*')

CHANNEL_EDGES = [
                 (900, 1800),
                 (1700, 2700),
                 (2500, 3500),
                 (3500, 4100),
                ]


class TestRefineLedLevel(CalibrateInrBase):
    
    def setup(self):
        self.logging.debug("TestRefineLedLevel.setup()")
        BaseTestInr.setup(self)
        ini_file_updater.setup(self)
    

    @classmethod
    def setup_class(cls):
        cls._reset_all_leds()
        cls.heater_pre_check = False
        super(TestRefineLedLevel, cls).setup_class(nfc_tag='')
    
    
    @classmethod
    def teardown_class(cls):
        cls._reset_all_leds()
        cls.heater_post_check = False
        super(TestRefineLedLevel, cls).teardown_class(format_sd=True)


    def test_refine_led_lvl(self):
        led_white_value = LED_AS_WHITE_VALUE
        self.logging.info('*** Test Start: Refine INR LED Level Test')
        try:
            '''
                Try running an INR and use the output to determine a final INR White Value Level
            '''
            self.inr_setup_no_patient()
            self.spike_found = False
            
            # Capture the log output to a string
            # WARNING!!!! This can cause a stack overflow if not carefully controlled
            assay_stream = io.BytesIO()
            assay_stream_handler = add_stream_handler(GpioLogger, assay_stream)
            
            try:
                _verdict = self.run_inr_sequence_with_ohct( DIGIPOT_VALUES,
                                                            LOWER_INR_TIMES,
                                                            WHOLE_BLOOD_FILTER)
            
            finally:
                # Ensure the additional stream output is closed and the memory released
                remove_stream_handler(GpioLogger, assay_stream_handler)
                lines = [line.strip() for line in assay_stream.readlines()]
                assay_stream.close()
            
            self.complete_to_end()
            
            prev_led_level = 0
            max_led_set_level = 0
            
            for line in lines:
                led_set_match = re.match(INR_LED_PATTERN, line)
                if led_set_match:
                    led_set_level = int(led_set_match.group(1))
                    if led_set_level == prev_led_level + 1:
                        max_led_set_level = max([max_led_set_level, led_set_level])
                    prev_led_level = led_set_level
            
            # Don't update if the max level is too low
            assert max_led_set_level != 0, "Refine INR LED: Failed to find any valid LED Level"
            
            if ((max_led_set_level > 30) and  (max_led_set_level + 1 < led_white_value)):
                led_white_value = max_led_set_level + 1
                led_initial_drop = 30 + ((led_white_value - 30) * 2) // 3
                
                self.logging.info("\nReassigning LED WHITE VALUE to {} and LED INITIAL DROP of {}".format(led_white_value,
                                                                                                          led_initial_drop))
                self._update_ini_file(led_white_value, led_initial_drop)
            
            else:
                self.logging.info("\nNot Reassigning LED WHITE VALUE or LED INITIAL DROP : The inital values were acceptable")
            
        except:
            self.logging.error(traceback.format_exc())
            raise
        
        finally:
            self._set_scan_window(CHANNEL_EDGES[0][0], CHANNEL_EDGES[0][1])

if __name__ == '__main__':
    pass
