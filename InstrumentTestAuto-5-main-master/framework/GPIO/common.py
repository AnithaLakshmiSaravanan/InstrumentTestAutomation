"""
Rewritten on 04 July 2020

@author: ndh


Deals with all GPIO settings provides interface for hardware to PI GPIO, and the CI Main Board
"""

from __future__ import absolute_import
try:
    import RPi.GPIO as GPIO     # @UnresolvedImport
    import spidev               # @UnresolvedImport
except ModuleNotFoundError:
    print("Raspberry Pi imports not found, assume we are running on a PC")

    class DummyGPIO:
        BCM = 11
        OUT = 0
        IN = 1
        HIGH = 1
        LOW = 0

        def __init__(self):
            self._mode = None
            self._warnings = True

        def setwarnings(self, flag):
            self._warnings = bool(flag)

        def setmode(self, mode):
            self._mode = mode

        def getmode(self):
            return self._mode

        def setup(self, channel, direction, initial=None, pull_up_down=None):
            pass

        def output(self, channel, value):
            pass

        def cleanup(self, channel=None):
            pass

        def input(self, channel):
            return 0

    class DummySpiDev:
        def __init__(self):
            self.max_speed_hz = None

        def open(self, bus, device):
            pass

        def xfer(self, data):
            return data

        def close(self):
            pass

    class DummySpiDevModule:
        SpiDev = DummySpiDev

    GPIO = DummyGPIO()
    spidev = DummySpiDevModule()

import time

from framework.decorators.gpio_decorators import ci_main_board_present
from framework.helpers.helpers import singleton

from framework.GPIO.gpio_constants import (APPLICATION_RTS_LISTEN, MODULE_CTS_TOGGLE, SDI, SRCLK, RCLK,
                                           NUM_REGISTER_BITS, RELAY_PIN_RANGE, LED_PIN_RANGE, RELAY_TO_REG_LOOKUP,
                                           CI_MAIN_BOARD_PRESENT)

from framework.GPIO.GPIO import LOGGING


class GpioSingleton(singleton):
    ci_board_present = CI_MAIN_BOARD_PRESENT


class h595_Shifter(GpioSingleton):
    """
        Class to control the TI SN74H595D Shifter on the CI Mainboard
        
        The TI 8-bit Shifter allows the Raspberry Pi to control multiple devices usig only 3 GPIO lines
            SDI   (LATCH_DATA line)
            SRCLK (Shift Register Clock)
            RCLK  (Storage Register Clock)
        
        Multiple 8-bit Shifters can be connected in series, with QH' output on the first shifter connecting to
        the LATCH_DATA on the next register (Please see the Schematic for the TI SN74H595D chipset)
        
        
        *****************************************************************************

        IMPORTANT!!!!
        ALL ACTIVE methods should have the decorater @ci_main_board_present attached.

        *****************************************************************************
        
    """
    def __init__(self):
        if super(h595_Shifter, self).__init__():
            self.write_pot_header = True
            self.pin_status_lst = ([0] * NUM_REGISTER_BITS)
            
            '''
                Relays 0-23 are connected as follows:
                Relay  0: Power Button
                Relay  1: Door Switch
                Relay  2 - 20 : Drive the SI Interface Board and are strip dependent (INR or Immuno)
                Relay 21: USB Disconnect to Reset the STM32 Programmer
                Relays 22 & 23 are not assigned
                
                The LEDs are SPI devices and aare connected to Relays 24 - 27
                
                A Thermistor is an SPI device connected to Relay 28
                
                Relays 29-31 spare pins on header P13 (See Schematic 8256 5171a)
            '''
            LOGGING.info("Initialising H595 Shifter...")
            self.base_ci_board = BasePiGPIO()
            self.gpio = self.base_ci_board.gpio
            if self.ci_board_present:
                self.spi = spidev.SpiDev()
                self.spi.open(0, 0)
                self.spi.max_speed_hz = 50000
                
                self._show_port_status()
                self._setup()
    
    
    def __exit__(self, _type, _value, _traceback):
        self.cleanup()
    
    @ci_main_board_present
    def _show_port_status(self):
        if __name__== "__main__" :
            if self.write_pot_header:
                LOGGING.info("\n              | ----------------------------  RELAYS  ---------------------------- |  |- LEDS -| TMP |SPARE| ")
                LOGGING.info("              0, 1, 2, 3, 4, 5, 6, 7, 8, 9, A, 1, 2, 3, 4, 5, 6, 7, 8, 9, B, 1, 2, 3, 4, 5, 6, 7, 8, 9, C, 1 ")
                self.write_pot_header = False
            LOGGING.info("Port Status: " + str(self.pin_status_lst))
    
    
    @ci_main_board_present
    def _setup(self):
        # Setup the Data (SDI) and Clock Lines as Output GPIOs
        self.gpio.setup(SDI, GPIO.OUT, initial=GPIO.LOW)
        self.gpio.setup(RCLK, GPIO.OUT, initial=GPIO.LOW)
        self.gpio.setup(SRCLK, GPIO.OUT, initial=GPIO.LOW)
        
        # Close door - Maybe not needed
        LOGGING.info("Closing the door...")
        self.write_pot_header=True
        self.set_relay(RELAY_TO_REG_LOOKUP["rl_2"])
    
    
    @ci_main_board_present
    def set_register_bit(self, pin):
        if (pin >= NUM_REGISTER_BITS):
            LOGGING.error("h595_Shifter.set_register_bit:: Attempt to set an invalid pin : {}".format(pin))
        else:
            self.pin_status_lst[pin] = 1
    
    
    @ci_main_board_present
    def clear_register_bit(self, pin):
        if (pin >= NUM_REGISTER_BITS):
            LOGGING.error("h595_Shifter.clear_register_bit:: Attempt to clear an invalid pin : {}".format(pin))
        else:
            self.pin_status_lst[pin] = 0
    
    
    @ci_main_board_present
    def reset_all_leds(self):
        """set all LED to 0 and turn off all relays"""
        for led in LED_PIN_RANGE:
            self.write_pot(led, 0)
    
    
    @ci_main_board_present
    def cleanup(self):
        LOGGING.info("\n------\nh595_Shifter : Resetting all LEDS and Strip Pins")
        self.reset_all_leds()
        
        self.write_pot_header=True
        for pin in RELAY_PIN_RANGE:
            self.clear_register_bit(pin)
        
        self.write_register_data()
        time.sleep(0.01)
    
    
    @ci_main_board_present
    def shift_register_clock_tick(self):
        self.gpio.output(SRCLK, GPIO.HIGH)
        self.gpio.output(SRCLK, GPIO.LOW)
    
    
    @ci_main_board_present
    def storage_register_clock_tick(self):
        self.gpio.output(RCLK, GPIO.HIGH)
        self.gpio.output(RCLK, GPIO.LOW)


    @ci_main_board_present
    def write_register_data(self):
        # write all the bits to the Shift Data
        for bit in range(NUM_REGISTER_BITS - 1, -1, -1):
            self.gpio.output(SDI, self.pin_status_lst[bit])
            self.shift_register_clock_tick()
        
        # Store Shift Data in the Storage Register
        self.storage_register_clock_tick()
        self._show_port_status()


    @ci_main_board_present
    def set_relay(self, pin):
        """set a port output"""
        self.write_pot_header = True
        self.set_register_bit(pin)
        self.write_register_data()


    @ci_main_board_present
    def clear_relay(self, pin):
        """clear a port output"""
        self.write_pot_header = True
        self.clear_register_bit(pin)
        self.write_register_data()
    
    
    @ci_main_board_present
    def write_pot(self, chan, illumination_value):
        """set an led channel to a value

            :param int chan: the channel to set

            :param int illumination_value: the value to set

        """
        msg = '****  Set L.E.D. channel: {!s} output to: {!s} ****'.format(
            chan, illumination_value)
        self.write_pot_header =True
        LOGGING.info(msg)
        for channel in LED_PIN_RANGE:
            if not channel == chan:
                self.set_register_bit(channel)
        self.clear_register_bit(chan)
        self.write_register_data()

        msb = (illumination_value >> 8)
        lsb = (illumination_value & 0xFF)
        self.spi.xfer([msb, lsb])

        for channel in LED_PIN_RANGE:
            if not channel == chan:
                self.clear_register_bit(channel)
        self.set_register_bit(chan)
        self.write_register_data()



class Fitlinxx_UART_Header(GpioSingleton):
    """
        Class to control the Fitlinxx Device on the CI Mainboard
        
        The UART has the control lines:
            TX    (Data Transmit)
            RX    (Data Receive)
            CTS   (Clear to Send)
            RTS   (Ready to Send)
        
        
        *****************************************************************************

        IMPORTANT!!!!
        ALL ACTIVE methods should have the decorater @ci_main_board_present attached.

        *****************************************************************************
        
    """
    def __init__(self):
        if super(Fitlinxx_UART_Header, self).__init__():
            self.base_ci_board = BasePiGPIO()
            self.gpio = self.base_ci_board.gpio
            if self.ci_board_present:
                self.gpio.setup(APPLICATION_RTS_LISTEN, GPIO.IN)
                self.gpio.setup(MODULE_CTS_TOGGLE, GPIO.OUT, initial=GPIO.HIGH)
    


class BasePiGPIO(singleton):
    """Class to control the state of the GPIO pins on the Raspberry Pi."""
    def __init__(self):
        if super(BasePiGPIO, self).__init__():
            self.gpio = GPIO
            if not self.gpio.getmode():
                self.gpio.setwarnings(False)
                LOGGING.info("GPIO Setup...")
                self._setup()


    def __exit__(self, _type, _value, _traceback):
        self.cleanup()
    

    def cleanup(self):
        LOGGING.info("BasePiGPIO Teardown ...")
        self.gpio.cleanup()


    def _setup(self):
        LOGGING.info('SETING UP Pi GPIO INTERFACE')
        self.gpio.setmode(GPIO.BCM)    # Number GPIOs using channel numbers on the Broadcom SOC
