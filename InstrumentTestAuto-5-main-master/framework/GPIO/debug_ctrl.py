"""Module for GPIO debug control"""

from __future__ import absolute_import
from framework.GPIO.common import singleton, BasePiGPIO
from framework.GPIO.gpio_constants import DEBUG_IO_CI_DEBUG_EVENT, DEBUG_IO_CI_FAILED, DEBUG_IO_CI_RUNNING

class DebugPiGPIO(singleton):
    
    """Class to control the state of the debug-related GPIO pins on the Raspberry Pi."""
    def __init__(self):
        if super(DebugPiGPIO, self).__init__():
            self.base_ci_board = BasePiGPIO()
            self.gpio = self.base_ci_board.gpio
            self.gpio.setup(DEBUG_IO_CI_RUNNING, self.gpio.OUT, initial=self.gpio.LOW)
            self.gpio.setup(DEBUG_IO_CI_FAILED, self.gpio.OUT, initial=self.gpio.LOW)
            self.gpio.setup(DEBUG_IO_CI_DEBUG_EVENT, self.gpio.OUT, initial=self.gpio.LOW)
    
    
    def cleanup(self):
        self.gpio.cleanup([DEBUG_IO_CI_DEBUG_EVENT, DEBUG_IO_CI_FAILED, DEBUG_IO_CI_RUNNING])


    def set_debug_pin(self, pin):
        self.gpio.output(pin, self.gpio.HIGH)
    
    
    def clear_debug_pin(self, pin):
        self.gpio.output(pin, self.gpio.LOW)
    
    
    def set_debugIO_CI_running(self, is_running):
        # set GPIO high if CI is currently running
        if is_running:
            self.set_debug_pin(DEBUG_IO_CI_RUNNING)
        else:
            self.clear_debug_pin(DEBUG_IO_CI_RUNNING)


    def set_debugIO_CI_failed(self, is_failed):
        # set GPIO high if CI has failed.
        if is_failed:
            self.set_debug_pin(DEBUG_IO_CI_FAILED)
        else:
            self.clear_debug_pin(DEBUG_IO_CI_FAILED)


    def set_debugIO_CI_event(self, is_event):
        # set GPIO high on a debug event
        if is_event:
            self.set_debug_pin(DEBUG_IO_CI_DEBUG_EVENT)
        else:
            self.clear_debug_pin(DEBUG_IO_CI_DEBUG_EVENT)
        