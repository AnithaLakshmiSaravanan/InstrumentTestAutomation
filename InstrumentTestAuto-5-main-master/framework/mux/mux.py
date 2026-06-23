"""
Module for GPIO USB switch and multiplexer control.
"""

from __future__ import absolute_import
from framework.config.system import CONFIG
from framework.GPIO.common import BasePiGPIO
from framework.helpers.helpers import singleton
from framework.logger.logger import get_logger

SELECT = CONFIG.getint('INPUT_PI_PINS', 'TP31')
OE = CONFIG.getint('INPUT_PI_PINS', 'TP32')

logger = get_logger(__name__, file_location=__name__ + '.log')


class UsbMux(singleton):

    """Control the state of the USB mux GPIO pins on the Raspberry Pi.

    The functionality of the USB mux is as follows:
        * When `SELECT` is low, the USB device should be connected to the Raspberry Pi.
        * When `SELECT` is high, the USB device should be connected to the instrument.
        * When `OE` is high, the USB device should be disconnected from both the
        Raspberry Pi and the instrument.

    """

    def __init__(self):
        if super(UsbMux, self).__init__():
            logger.debug('Initialising the USB mux GPIO ports, connected to the Raspberry Pi')
            self.ci_board = BasePiGPIO()
            # Initialise connected to the Raspberry Pi
            self.ci_board.gpio.setup(OE, self.ci_board.gpio.OUT, initial=self.ci_board.gpio.LOW)
            self.ci_board.gpio.setup(SELECT, self.ci_board.gpio.OUT, initial=self.ci_board.gpio.LOW)
            logger.debug('Set GPIO{} and GPIO{} as outputs'.format(SELECT, OE))

    def pi(self):
        """Switch the USB device to the Raspberry Pi."""
        logger.debug('USB mux switching to the Raspberry Pi')
        self.ci_board.gpio.output(OE, self.ci_board.gpio.LOW)
        self.ci_board.gpio.output(SELECT, self.ci_board.gpio.LOW)

    def instrument(self):
        """Switch the USB device to the instrument."""
        logger.debug('USB mux switching to the instrument')
        self.ci_board.gpio.output(OE, self.ci_board.gpio.LOW)
        self.ci_board.gpio.output(SELECT, self.ci_board.gpio.HIGH)

    def disconnect(self):
        """Turn off the USB device, disconnecting power and data."""
        logger.debug('Disconnecting USB mux from the Raspberry Pi/instrument')
        self.ci_board.gpio.output(OE, self.ci_board.gpio.HIGH)

    def is_connected(self):
        """Check if the USB device is on/off."""
        return self.ci_board.gpio.input(OE) == self.ci_board.gpio.LOW

    def is_pi_connected(self):
        """Check if the USB device is connected to the Raspberry Pi."""
        return self.is_connected() and self.ci_board.gpio.input(SELECT) == self.ci_board.gpio.LOW

    def is_instrument_connected(self):
        """Check if the USB device is connected to the instrument."""
        return self.is_connected() and self.ci_board.gpio.input(SELECT) == self.ci_board.gpio.HIGH
