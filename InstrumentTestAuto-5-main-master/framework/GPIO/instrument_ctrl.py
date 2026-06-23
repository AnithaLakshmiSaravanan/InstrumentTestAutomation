"""Module for GPIO instrument control"""

from __future__ import absolute_import
import time
from framework.decorators.gpio_decorators import ci_main_board_absent, ci_main_board_present
from framework.GPIO.common import GpioSingleton, h595_Shifter, BasePiGPIO
from framework.GPIO.gpio_constants import (POWER_OFF_PRESS_DURATION, POWER_ON_PRESS_DURATION, POWER_RELAY, DOOR_RELAY,
                                           STM32_RELAY, PWR_SWITCH, DOOR_SWITCH)
from framework.GPIO.GPIO import LOGGING



class PowerDoorPiGPIOCntrl(GpioSingleton):
    
    """
        Class to control the Power and Door Switches by GPIO on a standalone Raspberry Pi.        
        
        *****************************************************************************

        IMPORTANT!!!!
        ALL ACTIVE methods should have the decorater @ci_main_board_absent attached.

        *****************************************************************************

        
    """
    def __init__(self):
        if super(PowerDoorPiGPIOCntrl, self).__init__():
            self.base_ci_board = BasePiGPIO()
            self.gpio = self.base_ci_board.gpio
            if not self.ci_board_present:
                self.gpio.setup(PWR_SWITCH, self.gpio.OUT, initial=self.gpio.HIGH)
                self.gpio.setup(DOOR_SWITCH, self.gpio.OUT, initial=self.gpio.HIGH)
    
    @ci_main_board_absent
    def cleanup(self):
        self.gpio.cleanup([PWR_SWITCH, DOOR_SWITCH])


    @ci_main_board_absent
    def press_power_button(self):
        self.gpio.output(PWR_SWITCH, self.gpio.LOW)
    
    
    @ci_main_board_absent
    def release_power_button(self):
        self.gpio.output(PWR_SWITCH, self.gpio.HIGH)
    
    
    @ci_main_board_absent
    def open_door(self):
        self.gpio.output(DOOR_SWITCH, self.gpio.LOW)
    
    
    @ci_main_board_absent
    def close_door(self):
        self.gpio.output(DOOR_SWITCH, self.gpio.HIGH)
        

class InstrumentCtrl(GpioSingleton):
    instance_count = 0
    """Class to control the state of the instrument-related GPIO pins on the Raspberry Pi."""
    def __init__(self):
        self.instance_count += 1
        if super(InstrumentCtrl, self).__init__():
            self.h595 = h595_Shifter()
            self.PwrDoorCtrl = PowerDoorPiGPIOCntrl()
    
    
    @ci_main_board_present
    def reset_stm32_programmer(self):
        self.h595.set_relay(STM32_RELAY)
        time.sleep(2)
        self.h595.clear_relay(STM32_RELAY)
        time.sleep(2)


    def power_on(self):
        """Power on using the power button"""
        LOGGING.info("Power on")
        self.press_power_button()
        time.sleep(POWER_ON_PRESS_DURATION)
        self.release_power_button()


    def power_off(self):
        """Press and hold power button to power off"""
        LOGGING.info("Power off")
        self.press_power_button()
        time.sleep(POWER_OFF_PRESS_DURATION)
        self.release_power_button()


    def press_power_button(self):
        if self.ci_board_present:
            self.h595.set_relay(POWER_RELAY)
        else:
            self.PwrDoorCtrl.press_power_button()


    def release_power_button(self):
        if self.ci_board_present:
            self.h595.clear_relay(POWER_RELAY)
        else:
            self.PwrDoorCtrl.release_power_button()


    def open_door(self):
        """Open the UUT door"""
        LOGGING.info('Opening Door')
        if self.ci_board_present:
            self.h595.clear_relay(DOOR_RELAY)
        else:
            self.PwrDoorCtrl.open_door()


    def close_door(self):
        """Close the UUT door"""
        LOGGING.info('Closing Door')
        if self.ci_board_present:
            self.h595.set_relay(DOOR_RELAY)
        else:
            self.PwrDoorCtrl.close_door()
