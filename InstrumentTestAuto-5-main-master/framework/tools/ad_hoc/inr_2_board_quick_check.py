from __future__ import absolute_import
from __future__ import print_function
import RPi.GPIO as GPIO
import time
import spidev


SDI = 13
RCLK = 19
SRCLK = 26

APPLICATION_RTS_LISTEN = 17
MODULE_CTS_TOGGLE = 4

POWER_OFF_PRESS_DURATION = 5
POWER_ON_PRESS_DURATION = 0.5


power_pin = 0
door_pin = 1
strip_detect = 2
sample_detect = 3

fluid_position_1 = 4
fluid_position_2 = 5
fluid_position_3 = 7

WORD = 4 * 8
LED_RANGE = list(range(24, 28))
RELAY_RANGE = list(range(WORD - 8))
LED_0 = LED_RANGE[0]
LED_1 = LED_RANGE[1]
LED_2 = LED_RANGE[2]
LED_3 = LED_RANGE[3]


spi = spidev.SpiDev()
spi.open(0, 0)
spi.max_speed_hz = 5000


class PiGPIO(object):
    '''Class to control the state of the GPIO pins on the Raspberry Pi.

    This class is used by the framework via BaseTestCase

    '''

    def __init__(self):
        self.all_off = '0' * WORD
        self.all_on = '1' * WORD
        self.power = power_pin
        self.door = door_pin
        self.strip_detect = strip_detect
        self.sample_detect = sample_detect
        self.fluid_1 = fluid_position_1
        self.fluid_2 = fluid_position_2
        self.fluid_3 = fluid_position_3
        self.led = LED_0

        self.inr_strip_chan = [self.fluid_3, self.led, self.fluid_2,
                               self.fluid_1, self.sample_detect, self.strip_detect]
        self.state = self.all_off
        if not GPIO.getmode():
            GPIO.setwarnings(False)
            self.setup()

# def __exit__(self, type, value, traceback):
# self.cleanup()

    def setup(self):
        GPIO.setmode(GPIO.BCM)    # Number GPIOs by its physical location
        GPIO.setup(SDI, GPIO.OUT)
        GPIO.setup(RCLK, GPIO.OUT)
        GPIO.setup(SRCLK, GPIO.OUT)
        GPIO.setup(APPLICATION_RTS_LISTEN, GPIO.IN)
        GPIO.setup(MODULE_CTS_TOGGLE, GPIO.OUT)
        GPIO.output(MODULE_CTS_TOGGLE, GPIO.HIGH)
        GPIO.output(SDI, GPIO.LOW)
        GPIO.output(RCLK, GPIO.LOW)
        GPIO.output(SRCLK, GPIO.LOW)
        self.cleanup()

    def hc595_in(self):
        for bit in range(WORD - 1, -1, -1):
            GPIO.output(SRCLK, GPIO.LOW)
            GPIO.output(SDI, int(self.state[bit]))
            GPIO.output(SRCLK, GPIO.HIGH)

    def hc595_out(self):
        GPIO.output(RCLK, GPIO.LOW)
        GPIO.output(RCLK, GPIO.HIGH)

    def set_register(self):
        self.hc595_in()
        self.hc595_out()

    def cleanup(self):
        for led in LED_RANGE:
            self.write_pot(led, 0)
        self.set_all_off()

    def set_channel_on(self, update):

        update_list = list(self.state)

        try:
            for item in update:
                update_list[item] = '1'
        except TypeError:
            update_list[update] = '1'

        self.state = ''.join(update_list)
        self.set_register()

    def set_channel_off(self, update):
        update_list = list(self.state)

        try:
            for item in update:
                update_list[item] = '0'
        except TypeError:
            update_list[update] = '0'

        update = ''.join(update_list)
        if not self.state == update:
            self.state = update
            self.set_register()

    def set_all_on(self):
        for p in range(WORD):
            self.set_channel_on(p)

    def set_all_off(self):
        self.state = self.all_off
        self.set_register()
# for p in RELAY_RANGE:
# self.set_channel_off(p)

    def write_pot(self, chan, input):
        for channel in LED_RANGE:
            if not channel == chan:
                self.set_channel_on(channel)

        self.set_channel_off(chan)

        msb = input >> 8
        lsb = input & 0xFF
        spi.xfer([msb, lsb])

        for channel in LED_RANGE:
            if not channel == chan:
                self.set_channel_off(channel)

        self.set_channel_on(chan)

    def power_on(self):
        self.set_channel_on([self.power])
        time.sleep(POWER_ON_PRESS_DURATION)
        self.set_channel_off([self.power])

    def power_off(self):
        self.set_channel_on([self.power])
        time.sleep(POWER_OFF_PRESS_DURATION)
        self.set_channel_off([self.power])

    def close_door(self):
        self.set_channel_on([self.door])

    def open_door(self):
        self.set_channel_off([self.door])

    def insert_strip(self):
        self.set_channel_on([self.strip_detect])

    def add_sample(self):
        self.set_channel_on([self.sample_detect])

    def fluid_position_1_chan_1(self):
        self.set_channel_on([self.fluid_1])

    def fluid_position_2_chan_1(self):
        self.set_channel_on([self.fluid_2])

    def fluid_position_3_chan_1(self):
        self.set_channel_on([self.fluid_3])

    def remove_strip(self):
        self.write_pot(self.led, 0)
        self.set_channel_off(
            [self.strip_detect, self.sample_detect, self.fluid_1, self.fluid_2, self.fluid_3])


import time
x = PiGPIO()
on = x.set_channel_on
off = x.set_channel_off


def loop():

    for relay in RELAY_RANGE:
        on(relay)
        for led in LED_RANGE:
            x.write_pot(led, 60)
            time.sleep(0.2)
            x.write_pot(led, 0)
        time.sleep(0.01)
        off(relay)


try:
    while True:
        loop()
except:
    print('cleaning up')
    x.cleanup()
